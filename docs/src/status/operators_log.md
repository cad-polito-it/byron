# operators_log

Function.

| | |
| --- | --- |
| Source | `status.py` |
| Code last changed | `f79aede`, 2026-12-22, version 0.8a2.dev0 (feat(sys)!: rename log_operators to operators_log and polish reports) |
| Page written | 2026-12-24 |

## Overview

Logs the genetic operators and their statistics, one line each, at INFO level: sorted by number of parents (initializers first) and name, with the kind (`init`, `mut`, `xover`). It is the plain-text alternative to [`operators_stats`](operators_stats.md). The kind is looked up in a dict with keys `None`, 1 and 2, so an operator with 0 or 3 or more parents raises `KeyError` (not reported in `extras/known-bugs.md`).

## Pseudocode

```text
all_ops ← operators sorted by (num_parents, name), initializers first        # [1]
log the title                                                                # [2]
for op ∈ all_ops: log "* name (kind or 'n parents') ..... stats"                            # [3]
```

## Implementation

```python
def operators_log() -> None:
    # [step 1]
    all_ops = sorted(
        get_operators(),
        key=lambda o: (o.num_parents if o.num_parents is not None else -1, o.__name__),
    )
    descr = {None: 'init', 1: 'mut', 2: 'xover'}

    # [step 2]
    byron_logging.info("[b]GENETIC OPERATORS[/b]")
    # [step 3]
    for op in all_ops:
        # NOTE[CC]: fix M24, operators with 0 or 3+ parents have no label
        # (24-dec-2026)
        name = f'{op.__name__} ({descr.get(op.num_parents, f"{op.num_parents} parents")})'
        byron_logging.info("[blue]*[/blue] %s: %s", format(name, '.<50s'), op.stats)
```
