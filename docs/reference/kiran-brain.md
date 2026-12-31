# kiran-brain.cyr

dist/kiran-brain.cyr: a brain for whoever has one. It goes behind the core and mastishk.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## brain

A brain, by mastishk: what is in it of dopamine, serotonin and the like, how tired and how stressed it is,
and what the time of day does to it. kiran only keeps it with its entity. A game lets its time go by, by mastishk's
own calls, when it wants to have that for a figure:

```cyrius
var n: KiranNeuralState;
kiran_neural_init(&n, &err)?;
kiran_set(world, e, &n, &err)?;
...
var here: *KiranNeuralState = kiran_get<KiranNeuralState>(world, e);
var t, v = msk_brain_state_tick(kiran_neural_brain(here), 60.0);
```

```cyrius
# A brain, and whether it does anything, which is for the game to go by.
struct KiranNeuralState { brain: MskBrainState; active: bool; }

# The brain itself, for mastishk's calls.
fn kiran_neural_brain(n: *KiranNeuralState): *MskBrainState

# Gives back what it has in memory, of one that no world has taken.
fn kiran_neural_drop(n: *KiranNeuralState): i64

# The brain of a healthy, rested adult, as mastishk has it. `Err` without memory.
fn kiran_neural_init(n: *KiranNeuralState, err: *KiranError): Result
```
