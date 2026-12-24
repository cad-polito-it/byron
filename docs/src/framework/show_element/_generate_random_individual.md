# _generate_random_individual

Function.

| | |
| --- | --- |
| Source | `framework/show_element.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


## Overview

Generates a random individual from a frame or macro, with a fixed seed, without disturbing the run: the state of the global random generator is saved, the generator is seeded, [`random_individual`](../../operators/initializers/random_individual.md) is called until it returns something, and the state is restored. Used by the functions of the module.

## Pseudocode

```text
state ← rrandom.state; rrandom.seed(seed)         # [1]
while no individuals: individuals ← random_individual(frame)   # [2]
rrandom.state ← state                             # [3]
return the first individual                       # [4]
```

## Implementation

```python
def _generate_random_individual(
    frame: type[SElement],
    *,
    seed: int | None = 42,
) -> Individual:
    # [step 1]
    rrandom_state = rrandom.state
    rrandom.seed(seed)
    # [step 2]
    # the initializer may fail (e.g., a depth limit): try again
    random_individuals: list[Individual] = []
    while not random_individuals:
        random_individuals = random_individual(frame)
    # [step 3]
    rrandom.state = rrandom_state
    # [step 4]
    return random_individuals[0]
```
