# generate_individual

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/initializers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/initializers.py) |
| **Code time** | 21-Dec-2026 14:21:31 |
| **Commit** | [`c9cb92a`](https://github.com/cad-polito-it/byron/commit/c9cb92acac92cc7d39938c257b11faf96a9b38e1) *feat(operators)!: abort no-op offspring and count outcomes per call* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Generates a valid random individual by calling [`random_individual`](random_individual.md) up to `max_attempts` times (`MAX_ATTEMPTS`, 10,000, by default). It is not a genetic operator: a convenience for code that needs one individual, such as tests, notebooks and `show_element`, now that `random_individual` makes one attempt per call and aborts if it fails (the retries of fix L33 were moved here, 22-dec-2026). Raises [`ByronError`](../../user_messages/exception/ByronError.md) if no call gives a valid individual, e.g., because every production of a [`bnf`](../../framework/bnf/bnf.md) rule is recursive, or a check can never hold; the message names the most frequent reason, taken from the abort reasons recorded since the start of the call.

## Pseudocode

```text
attempts ← MAX_ATTEMPTS if max_attempts = None else max_attempts   # [1]
before ← copy of the abort reasons of random_individual         # [2]
repeat attempts times: if random_individual(top_frame) gives offspring: return the first   # [3]
reasons ← abort reasons − before                                # [4]
reason, count ← the most common, or ("unknown", attempts)       # [4]
raise ByronError naming the reason                              # [5]
```

## Implementation

```python
def generate_individual(top_frame, *, max_attempts=None) -> Individual:
    # [step 1]
    attempts = MAX_ATTEMPTS if max_attempts is None else max_attempts
    # [step 2]
    # (Any: the attributes that the decorator adds are unknown to Callable)
    initializer: Any = random_individual
    before = Counter(initializer.abort_reasons)
    # [step 3]
    for _ in range(attempts):
        if offspring := initializer(top_frame):
            return offspring[0]
    # [step 4]
    reasons = initializer.abort_reasons - before
    reason, count = reasons.most_common(1)[0] if reasons else ("unknown", attempts)
    # [step 5]
    raise ByronError(
        f"no valid individual of {top_frame!r} in {attempts:,} attempts: ... — the most frequent reason, in {count:,} attempts, was: {reason} ..."
    )
```
