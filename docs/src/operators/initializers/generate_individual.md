# generate_individual

Function, defined in `src/byron/operators/initializers.py`.

## Overview

Returns one valid random individual, calling the initializer `random_individual` until it gives one. It is not a genetic operator, so the EAs never draw it: it is a convenience for code that needs an individual, such as tests, notebooks and examples, since `random_individual` makes one attempt per call and aborts if it fails. After `max_attempts` calls, `MAX_ATTEMPTS` (10,000) by default, it raises `ByronError`, which names the most frequent reason of the aborts, such as a depth limit or a check that never holds. Added on 22-Dec-2026, with the retries that `random_individual` made inside each call until then (known bug L33).

## Pseudocode

```text
attempts ← MAX_ATTEMPTS if max_attempts is None else max_attempts     # (1)
before ← copy of random_individual.abort_reasons                       # (1)
repeat attempts times:                                                 # (2)
    offspring ← random_individual(top_frame)                           # (2)
    if offspring ≠ []: return offspring[0]                             # (2)
reasons ← random_individual.abort_reasons − before                     # (3)
raise ByronError naming the most frequent of reasons                   # (3)
```

## Steps

1. Take the number of attempts, and the counts of the reasons of the aborts of `random_individual` so far, which the `@genetic_operator` wrapper keeps in `abort_reasons`.
2. Call `random_individual` until it returns an individual, and return it.
3. If every call aborted, raise `ByronError` with the most frequent reason among those of these calls, and how many calls it caused, with a hint on the usual causes: the recursion and the `depth_limit` of the frames, and checks such as `max_instances`.
