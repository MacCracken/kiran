# 009 — An error is a code, and its text lies in the caller's record

**Status**: Accepted (the maintainer, 2026-12-29: "Yes, name it"). It was built in phase 1.1 without being asked for, with texts copied from 1.1.0; those are gone
**Date**: 2026-12-29

## Context

1.1.0's functions return `Result<T, KiranError>`. An error there carries what it is about: an entity, a name or a message of any length. In Cyrius a `Result` is two words, `Ok` or `Err` and one value, so the error itself does not fit in. The libraries that kiran stands on do it in different
ways: some return a code, some `Err(code)`, and raasta fills a record whose message has memory of its own.

## Decision

**A function that can fail returns `Ok(value)` or `Err(code)`, and takes `err: *KiranError` last, which may be 0.** It writes to the record only when it fails. `?` passes a failure on, and the record at the top still has its text.

**The text names what is wrong**, the entity, the file or the key: `there is no such entity: 3v1`, `entity 3v1 has no component Health`, `line 28: there is no such parent: tabel`. It is worded as in katachi, hada, tawami and ayatsuri: a short sentence that begins small and has no full stop, "there is no such ...". Nothing stands in front of it to say what kind of error it is; the code does that. Log lines and the `kiran` command speak the same way.

**The text lies in the record**, 1,007 bytes of it. The record is 1,024 bytes, usually on the stack. A longer text is cut at the end of a character and marked with `…`.

**What a game's own code fails with gets its name in front**: `gravity: there is no such entity: 3v1`, for a system or a state called gravity. And a failure stops nobody else: the other systems of that step still run, the game still goes to its next state, the other commands are still done. The first failure is what is told; of jobs that run at the same time it is that of the smallest number, `job 3: ...`, so that it doesn't depend on who was quicker. In 1.1.0 systems and states could not say that something went wrong.

Codes 1 to 7 are 1.1.0's variants in their order, so that a program can still tell them apart. The port has three more: `KIRAN_ERR_OUT_OF_MEMORY`, where Rust ends the process, `KIRAN_ERR_INVALID_ARGUMENT`, for what Rust's types rule out, and since phase 4.2 `KIRAN_ERR_FILE`, for a file that can't be read or a path that may not be used, where 1.1.0 only said no.

## Consequences

- **Positive** — A record needs no beginning and no end, and cannot leak. Telling that there is no memory needs none.
- **Positive** — Whoever passes 0 pays nothing: a failure costs 7 ns, and 208 with its text.
- **Negative** — A text past 1,007 bytes is cut, where 1.1.0 had it whole. That takes a file path of nearly that length. Lists of problems, such as `validate_scene`'s, are no errors and keep their length.
- **Negative** — Every function that can fail has one argument more than in Rust.
- **Neutral** — The record is garbage before the first failure. Whoever reads it looks at the result first.

## Alternatives considered

- **A message with memory of its own**, as raasta has it. Each record then has to be begun and dropped, on every way out of a function, and `out of memory` could not say so.
- **A code and one fixed sentence for it**, as in katachi, hada and tawami. The calls are simpler, but `there is no such entity` is no help among hundreds.
- **A code alone.** The text would have to be put together by the caller, who at the top of a program no longer knows which entity it was.
- **The last error kept by the library.** Jobs run on several threads, and one would read another's error.
