# _is_swappable

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Tells whether a node attribute is a parameter that `swap_selement` exchanges: any parameter, plain or structural, except the shared ones, which have the same value in every individual.

Used by the genetic operator `swap_selement`, directly or through other helpers.

## Pseudocode

```text
return param is a ParameterABC and not a ParameterSharedABC                # (1)
```

## Steps

1. Accept parameters, and reject shared parameters and any other attribute, such as `_selement` or `_type`.
