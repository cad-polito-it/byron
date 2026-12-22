# ParameterPicker.to_json

Method of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

Returns the four values as a dictionary, which `simple_ea` saves in `ea_state['parameter_picker']` of each checkpoint.

## Pseudocode

```text
return copy of values          # (1)
```

## Steps

1. Return a copy, so that the caller cannot change the picker.
