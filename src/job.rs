//! Job system — thread pool for spreading work over CPU cores.
//!
//! Provides a [`JobPool`] that dispatches closures to worker threads. Store it as
//! a [`World`](crate::World) resource and use it inside a system; the
//! [`Scheduler`](crate::Scheduler) itself runs systems one after another.

use std::any::Any;
use std::panic::{AssertUnwindSafe, catch_unwind, resume_unwind};
use std::sync::{Arc, Condvar, Mutex, MutexGuard, PoisonError};

/// A job pool backed by a fixed number of worker threads.
///
/// Jobs are closures sent to idle workers. The pool uses a shared work queue
/// and worker threads that park when idle. A panicking job does not take its
/// worker down.
pub struct JobPool {
    workers: Vec<std::thread::JoinHandle<()>>,
    sender: Option<crossbeam_channel::Sender<Job>>,
    worker_count: usize,
}

type Job = Box<dyn FnOnce() + Send + 'static>;

/// Run a detached job; there is nobody to hand a panic to, so log it.
fn run_detached(job: impl FnOnce()) {
    if catch_unwind(AssertUnwindSafe(job)).is_err() {
        tracing::error!("job panicked");
    }
}

/// The jobs of one [`JobPool::scope`] call, shared by every thread working on them.
struct Scope<F> {
    state: Mutex<ScopeState<F>>,
    finished: Condvar,
}

struct ScopeState<F> {
    jobs: std::vec::IntoIter<F>,
    running: usize,
    /// Payload of the first job that panicked.
    panic: Option<Box<dyn Any + Send>>,
}

impl<F: FnOnce()> Scope<F> {
    fn lock(&self) -> MutexGuard<'_, ScopeState<F>> {
        self.state.lock().unwrap_or_else(PoisonError::into_inner)
    }

    fn next_job(&self) -> Option<F> {
        let mut state = self.lock();
        let job = state.jobs.next()?;
        state.running += 1;
        Some(job)
    }

    /// Run jobs until none are left to start.
    fn work(&self) {
        while let Some(job) = self.next_job() {
            let result = catch_unwind(AssertUnwindSafe(job));
            let mut state = self.lock();
            state.running -= 1;
            if let Err(payload) = result {
                state.panic.get_or_insert(payload);
            }
            if state.running == 0 && state.jobs.len() == 0 {
                self.finished.notify_all();
            }
        }
    }
}

impl JobPool {
    /// Create a pool with the given number of worker threads (at least 1).
    ///
    /// If the system refuses to start that many threads, the pool runs with the
    /// ones it got; see [`worker_count`](Self::worker_count). Without any worker,
    /// jobs run on the calling thread.
    pub fn new(num_threads: usize) -> Self {
        let num_threads = num_threads.max(1);
        let (sender, receiver) = crossbeam_channel::unbounded::<Job>();
        let mut workers = Vec::with_capacity(num_threads);

        for i in 0..num_threads {
            let rx = receiver.clone();
            let spawned = std::thread::Builder::new()
                .name(format!("kiran-worker-{i}"))
                .spawn(move || {
                    while let Ok(job) = rx.recv() {
                        run_detached(job);
                    }
                });
            match spawned {
                Ok(handle) => workers.push(handle),
                Err(error) => {
                    tracing::error!(%error, started = i, wanted = num_threads, "failed to start worker thread");
                    break;
                }
            }
        }

        Self {
            worker_count: workers.len(),
            workers,
            sender: Some(sender),
        }
    }

    /// Create a pool sized to the number of available CPU cores (minus 1 for main thread).
    pub fn auto() -> Self {
        let cores = std::thread::available_parallelism()
            .map(|n| n.get())
            .unwrap_or(2);
        Self::new((cores - 1).max(1))
    }

    /// Submit a job to the pool and return without waiting for it.
    ///
    /// A panic in the job is logged. Jobs still queued when the pool is dropped
    /// are run first.
    pub fn submit(&self, job: impl FnOnce() + Send + 'static) {
        match &self.sender {
            Some(sender) if self.worker_count > 0 => {
                let _ = sender.send(Box::new(job));
            }
            _ => run_detached(job),
        }
    }

    /// Submit multiple jobs and wait for all to complete.
    ///
    /// The calling thread works on the jobs too, so this makes progress when all
    /// workers are busy, and a job may itself call `scope`.
    ///
    /// # Panics
    ///
    /// If a job panics, the others still run and the first panic then continues on
    /// the calling thread, as with [`std::thread::scope`].
    pub fn scope<F>(&self, jobs: Vec<F>)
    where
        F: FnOnce() + Send + 'static,
    {
        if jobs.is_empty() {
            return;
        }

        let helpers = self.worker_count.min(jobs.len() - 1);
        let scope = Arc::new(Scope {
            state: Mutex::new(ScopeState {
                jobs: jobs.into_iter(),
                running: 0,
                panic: None,
            }),
            finished: Condvar::new(),
        });
        for _ in 0..helpers {
            let scope = Arc::clone(&scope);
            self.submit(move || scope.work());
        }
        scope.work();

        // Every job has been started; wait for the ones on other threads.
        let mut state = scope.lock();
        while state.running > 0 {
            state = scope
                .finished
                .wait(state)
                .unwrap_or_else(PoisonError::into_inner);
        }
        let panic = state.panic.take();
        drop(state);
        if let Some(payload) = panic {
            resume_unwind(payload);
        }
    }

    /// Number of worker threads.
    #[must_use]
    #[inline]
    pub fn worker_count(&self) -> usize {
        self.worker_count
    }
}

impl Drop for JobPool {
    fn drop(&mut self) {
        // Drop sender to signal workers to exit
        self.sender.take();
        let current = std::thread::current().id();
        for worker in self.workers.drain(..) {
            // A job can hold the last reference to the pool; its worker cannot
            // wait for itself and ends once the job returns.
            if worker.thread().id() != current {
                let _ = worker.join();
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::{AtomicU32, Ordering};

    #[test]
    fn pool_creates_workers() {
        let pool = JobPool::new(4);
        assert_eq!(pool.worker_count(), 4);
    }

    #[test]
    fn pool_auto() {
        let pool = JobPool::auto();
        assert!(pool.worker_count() >= 1);
    }

    #[test]
    fn pool_submit_runs() {
        let pool = JobPool::new(2);
        let counter = Arc::new(AtomicU32::new(0));

        let c = counter.clone();
        pool.submit(move || {
            c.fetch_add(1, Ordering::SeqCst);
        });

        // Give it a moment to run
        std::thread::sleep(std::time::Duration::from_millis(50));
        assert_eq!(counter.load(Ordering::SeqCst), 1);
    }

    #[test]
    fn pool_scope_waits() {
        let pool = JobPool::new(4);
        let counter = Arc::new(AtomicU32::new(0));

        let jobs: Vec<_> = (0..10)
            .map(|_| {
                let c = counter.clone();
                move || {
                    c.fetch_add(1, Ordering::SeqCst);
                }
            })
            .collect();

        pool.scope(jobs);
        // All jobs must be done after scope returns
        assert_eq!(counter.load(Ordering::SeqCst), 10);
    }

    #[test]
    fn pool_scope_empty() {
        let pool = JobPool::new(2);
        pool.scope::<Box<dyn FnOnce() + Send>>(vec![]); // should not deadlock
    }

    #[test]
    fn pool_scope_single_job() {
        let pool = JobPool::new(2);
        let counter = Arc::new(AtomicU32::new(0));
        let c = counter.clone();
        pool.scope(vec![move || {
            c.fetch_add(42, Ordering::SeqCst);
        }]);
        assert_eq!(counter.load(Ordering::SeqCst), 42);
    }

    #[test]
    fn pool_many_jobs() {
        let pool = JobPool::new(4);
        let counter = Arc::new(AtomicU32::new(0));

        let jobs: Vec<_> = (0..1000)
            .map(|_| {
                let c = counter.clone();
                move || {
                    c.fetch_add(1, Ordering::SeqCst);
                }
            })
            .collect();

        pool.scope(jobs);
        assert_eq!(counter.load(Ordering::SeqCst), 1000);
    }

    #[test]
    fn panicking_job_keeps_worker_alive() {
        let pool = JobPool::new(1);
        pool.submit(|| panic!("expected in this test"));
        let (tx, rx) = crossbeam_channel::bounded(1);
        pool.submit(move || {
            let _ = tx.send(std::thread::current().name().map(str::to_owned));
        });
        let name = rx.recv_timeout(std::time::Duration::from_secs(10)).unwrap();
        assert_eq!(name.as_deref(), Some("kiran-worker-0"));
    }

    #[test]
    fn scope_panic_reaches_caller_after_all_jobs() {
        let pool = JobPool::new(2);
        let counter = Arc::new(AtomicU32::new(0));
        let jobs: Vec<_> = (0..20)
            .map(|i| {
                let c = counter.clone();
                move || {
                    assert_ne!(i, 3, "expected in this test");
                    c.fetch_add(1, Ordering::SeqCst);
                }
            })
            .collect();

        assert!(catch_unwind(AssertUnwindSafe(|| pool.scope(jobs))).is_err());
        assert_eq!(counter.load(Ordering::SeqCst), 19);

        // The pool is still usable.
        let c = counter.clone();
        pool.scope(vec![move || {
            c.fetch_add(1, Ordering::SeqCst);
        }]);
        assert_eq!(counter.load(Ordering::SeqCst), 20);
    }

    #[test]
    fn nested_scope_finishes() {
        let pool = Arc::new(JobPool::new(1));
        let counter = Arc::new(AtomicU32::new(0));
        let outer: Vec<_> = (0..4)
            .map(|_| {
                let pool = pool.clone();
                let counter = counter.clone();
                move || {
                    let inner: Vec<_> = (0..4)
                        .map(|_| {
                            let c = counter.clone();
                            move || {
                                c.fetch_add(1, Ordering::SeqCst);
                            }
                        })
                        .collect();
                    pool.scope(inner);
                }
            })
            .collect();
        pool.scope(outer);
        assert_eq!(counter.load(Ordering::SeqCst), 16);
    }

    #[test]
    fn pool_dropped_by_its_own_job() {
        let pool = Arc::new(JobPool::new(2));
        let (go, wait) = crossbeam_channel::bounded::<()>(1);
        let (done, finished) = crossbeam_channel::bounded::<()>(1);
        let last = pool.clone();
        pool.submit(move || {
            let _ = wait.recv();
            drop(last);
            let _ = done.send(());
        });
        drop(pool);
        go.send(()).unwrap();
        finished
            .recv_timeout(std::time::Duration::from_secs(10))
            .unwrap();
    }

    #[test]
    fn pool_drop_cleans_up() {
        let pool = JobPool::new(2);
        drop(pool); // should not panic or hang
    }

    #[test]
    fn pool_as_world_resource() {
        let mut world = crate::World::new();
        world.insert_resource(JobPool::new(2));
        let pool = world.get_resource::<JobPool>().unwrap();
        assert_eq!(pool.worker_count(), 2);
    }
}
