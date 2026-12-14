# check

Function, defined in `/src/byron/ea/check.py`.

## Overview

Prints, as a Markdown list, the built-in genetic operators grouped into initializers, mutations and crossovers, each with its statistics. It reports the operators found by `get_operators()`, not those actually passed to an EA, and never user-defined ones (known bug H4).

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
