# random_individual

Function.

| | |
| --- | --- |
| Source | `operators/initializers.py` |
| Code last changed | `c9cb92a`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: abort no-op offspring and count outcomes per call) |
| Page written | 2026-12-24 |


## Overview

Initializer (`num_parents=None`): generates a random individual from the top frame, by unrolling it into a new individual, once. The caller retries if the call aborts: [`simple_ea`](../../ea/simple_ea/simple_ea.md) gives up after many aborts in a row and names the most frequent reason, which the `@genetic_operator` wrapper records in `abort_reasons`. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if the unrolling fails (e.g., a recursive [`bnf`](../../framework/bnf/bnf.md) rule goes deeper than its `depth_limit`) or if the individual is not valid; the message names the reason, e.g., the first check that fails ([`_failed_check`](_failed_check.md)). It returns a list with the new individual.

## Pseudocode

```text
individual ← Individual(top_frame)                                    # [1]
try: if unroll_individual(individual, top_frame): return [individual]  # [2]
on ByronOperatorFailure: re-raise with its text (or a default)         # [3]
fail with _failed_check(individual)                                    # [4]
```

## Implementation

```python
@genetic_operator(num_parents=None)
def random_individual(top_frame: type[FrameABC]) -> list[Individual]:
    # NOTE[CC]: one attempt per call, which aborts with its reason; the retries, and giving up
    # (fix L33), are left to the caller (22-dec-2026)
    # [step 1]
    new_individual = Individual(top_frame)
    try:
        # [step 2]
        if unroll_individual(new_individual, top_frame) is not None:
            return [new_individual]
    except ByronOperatorFailure as failure:
        # [step 3]
        raise ByronOperatorFailure(str(failure) or "the unrolling failed") from failure
    # [step 4]
    raise ByronOperatorFailure(_failed_check(new_individual))
```
