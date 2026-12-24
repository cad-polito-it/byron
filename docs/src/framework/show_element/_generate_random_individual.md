# _generate_random_individual

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/show_element.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/show_element.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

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
