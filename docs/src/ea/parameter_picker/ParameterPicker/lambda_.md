# ParameterPicker.lambda_

Property of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

The number of operator calls of the generation that work, i.e., create something, however many individuals (until 22-Dec-2026, the number of all the operator calls, aborted ones included): `simple_ea` draws operators until it has them, redrawing those that abort. It asks for it at the start of each generation, so that a later picker can change it from one generation to the next.

## Pseudocode

```text
return values['lambda_']            # (1)
```

## Steps

1. Return the current value.
