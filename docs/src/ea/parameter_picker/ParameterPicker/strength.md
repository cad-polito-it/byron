# ParameterPicker.strength

Method of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

The strength passed to the mutations that take one, in (0, 1]. In this version it is constant; before 21-Dec-2026 it was the temperature of the `Estimator`, which cooled near the target. `simple_ea` asks for it each time it needs it, so that a later picker can change it from one generation to the next.

## Pseudocode

```text
return values['strength']            # (1)
```

## Steps

1. Return the current value.
