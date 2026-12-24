# tournament_selection

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/selection.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/selection.py) |
| **Code time** | 15-Dec-2026 10:24:13 |
| **Commit** | [`fec92d5`](https://github.com/cad-polito-it/byron/commit/fec92d5f7cba5bdeb7770ae9bd42126d5c8d0b40) *feat(ea)!: select parents by fitness tournaments of two, drop topk EA* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Selects an individual of a population with a tournament: it draws the contenders with replacement and returns the one with the highest fitness. A fractional part of `tournament_size` is the probability of one more contender (2.5 means 2 or 3, with equal odds). Called by [`simple_ea`](../simple_ea/simple_ea.md) once per parent, with the `tournament_size` of the [`ParameterPicker`](../parameter_picker/ParameterPicker.md). It draws from `rrandom`: one choice per contender, plus one boolean even when the size is an integer. Invalid sizes (below 1) fail an `assert`, in paranoia mode only.

## Pseudocode

```text
assert tournament_size ≥ 1                                            # [1]
candidates ← ⌊tournament_size⌋ individuals drawn with replacement      # [2]
with probability frac(tournament_size): add one more                   # [3]
return the candidate of highest fitness                                # [4]
```

## Implementation

```python
def tournament_selection(population: Population, tournament_size: float = 2) -> Individual:
    # [step 1]
    # paranoia only
    assert check_value_range(tournament_size, min_=1)
    # [step 2]
    candidates = [rrandom.choice(population.individuals) for _ in range(int(tournament_size))]
    # [step 3]
    # the boolean is drawn even for p_true = 0, as the draws belong to the
    # seeded run
    if rrandom.boolean(p_true=tournament_size % 1):
        candidates.append(rrandom.choice(population.individuals))
    # [step 4]
    # ties go to the first of the draw
    return max(candidates, key=lambda i: i.fitness)
```
