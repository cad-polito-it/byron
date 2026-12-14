# top_k_tournament_selection

Function, defined in `/src/byron/ea/selection.py`.

## Overview

Runs a tournament among `tournament_size` individuals drawn at random, with replacement, and returns the best `max_selectable` of them. The candidates are drawn with replacement, so the winners may repeat even without `with_replacement` (known bug L1). With a `tournament_cost_function`, it is called as `f(candidates, max_selectable)` and must return the sorted candidates, which does not match what `topk_tournament_ea` documents (known bug M7).

## Pseudocode

```text
assert tournament_size ≥ 1 and 1 ≤ max_selectable ≤ tournament_size       # (1)
if len(population) < tournament_size: log warning                         # (2)
C ← [choice(population.individuals) for 1 … tournament_size]              # (3)
if cost function: S ← cost_function(C, max_selectable)                    # (4)
else: S ← C sorted by fitness, best first                                 # (4)
if with_replacement: return [S[i mod len(S)] for i in 0 … max_selectable − 1]  # (5)
return S[:max_selectable]                                                 # (5)
```

## Steps

1. In paranoia mode, check the sizes; `max_selectable` is checked with a plain `assert`.
2. Warn if the population is smaller than the tournament.
3. Draw the candidates uniformly, with replacement.
4. Sort them by the cost function, or by fitness from the best.
5. Return the first `max_selectable`; with replacement, cycle over the sorted list, which gives the same result, since `max_selectable` never exceeds the number of candidates.
