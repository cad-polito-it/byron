# check

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/check.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/check.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Prints a Markdown report of the registered genetic operators, grouped as initializers, mutations and crossovers, with the statistics of each one. It takes no arguments, returns nothing and never fails; it is a debugging aid, not used by the EAs.

## Pseudocode

```text
print the title                                                      # [1]
for each group in (init, mutation, crossover):                       # [2]
    print the group heading                                          # [2]
    for op ∈ get_operators() with num_parents in the group:          # [3]
        print "* qualname [stats]"                                   # [3]
```

## Known bugs

- **W2** (Weird): it reports the statistics of every registered operator, not of the `operators=[...]` actually used.

## Implementation

```python
def check() -> None:
    # [step 1]
    print("## GENETIC OPERATORS")
    # [step 2]
    # initializers have num_parents None, mutations 1, crossovers more than 1
    print("\n### INIT\n")
    # [step 3]
    # one line per operator, with its Statistics
    for op in [o for o in get_operators() if o.num_parents is None]:
        print(f"* {op.__qualname__} [{op.stats}]")
    print("\n### MUTATION\n")
    for op in [o for o in get_operators() if o.num_parents is not None and o.num_parents == 1]:
        print(f"* {op.__qualname__} [{op.stats}]")
    print("\n### CROSSOVER\n")
    for op in [o for o in get_operators() if o.num_parents is not None and o.num_parents > 1]:
        print(f"* {op.__qualname__} [{op.stats}]")
```
