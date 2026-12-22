# ParameterPicker.tournament_size

Property of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

The number of contenders in the tournament that selects each parent, passed to `tournament_selection`; a fractional part is the probability of one more. `simple_ea` asks for it each time it needs it, so that a later picker can change it from one generation to the next.

## Pseudocode

```text
return values['tournament_size']            # (1)
```

## Steps

1. Return the current value.
