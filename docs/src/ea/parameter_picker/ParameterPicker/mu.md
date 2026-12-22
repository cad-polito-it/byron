# ParameterPicker.mu

Property of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

The size of the population, kept by the survival selection of each generation and reached by the initial population. `simple_ea` asks for it each time it needs it, so that a later picker can change it from one generation to the next.

## Pseudocode

```text
return values['mu']            # (1)
```

## Steps

1. Return the current value.
