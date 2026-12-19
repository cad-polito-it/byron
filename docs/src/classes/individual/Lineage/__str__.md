> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Lineage.__str__

Method of `Lineage`, defined in `src/byron/classes/individual.py`.

## Overview

Formats a lineage as a call, the operator name followed by its parents, e.g. `add_macro_to_bunch(𝐢12 (…))`. Parents are weak proxies; a parent that has been garbage-collected is shown as `☠`. A lineage without an operator, such as that of a clone, is printed as `None(…)`; before 17-Dec-2026 it raised `AttributeError` (known bug M9).

## Pseudocode

```text
parents ← []                                                  # (1)
for p in self.parents:                                        # (1)
    try: parents += [str(p)]                                  # (1)
    on ReferenceError: parents += ['☠']                       # (1)
name ← operator.__name__, or 'None' without an operator      # (2)
return name + '(' + join(parents, ', ') + ')'                 # (2)
```

## Steps

1. Convert each parent to a string; if the weak proxy is dead, use `☠` instead.
2. Return the name of the operator, or `None` if there is none, followed by the parents in parentheses.
