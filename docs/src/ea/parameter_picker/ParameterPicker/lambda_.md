# ParameterPicker.lambda_

Method of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

The number of operator calls of the generation: each call gives zero or more offspring. `simple_ea` asks for it each time it needs it, so that a later picker can change it from one generation to the next.

## Pseudocode

```text
return values['lambda_']            # (1)
```

## Steps

1. Return the current value.
