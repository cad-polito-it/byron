> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# check

Function, defined in `src/byron/ea/check.py`.

## Overview

Prints, as a Markdown list, the genetic operators grouped into initializers, mutations and crossovers, each with its statistics. It reports the operators listed by `get_operators()`, built-in and registered, not those actually passed to an EA.

## Pseudocode

```text
print '## GENETIC OPERATORS'                                              # (1)
print '### INIT';      for op in get_operators() with num_parents None: print op, stats  # (2)
print '### MUTATION';  for op with num_parents = 1: print op, stats       # (2)
print '### CROSSOVER'; for op with num_parents > 1: print op, stats       # (2)
```

## Steps

1. Print the title.
2. For each group, print its heading and one bullet per operator, with its qualified name and its `Statistics` in brackets. Nothing is returned.
