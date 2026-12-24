# check

Function.

| | |
| --- | --- |
| Source | `ea/check.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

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
