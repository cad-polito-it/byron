# OperatorPicker.operators

Property of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

The operators of the picker, in the order given to `__init__`, which is also the order in which ties are broken.

## Pseudocode

```text
return [arm.operator for arm in arms]           # (1)
```

## Steps

1. Return a new list of the operators.
