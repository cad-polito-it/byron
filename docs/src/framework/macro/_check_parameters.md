# _check_parameters

Private function, defined in `/src/byron/framework/macro.py`.

## Overview

The node check added to every macro: a macro node is valid if each of its parameters accepts its current value, according to the parameter's `is_correct`.

## Pseudocode

```text
return all(A[p].is_correct(A[p].value) for p in A if p does not start with '_' or '%')  # (1)
```

## Steps

1. Read the attributes of the node (`NodeView.node_attributes`, cached in the view), skip the internal ones (starting with `_`, such as `_type` and `_selement`, or with `%`, such as `%old_label`), and check the value of every other one, i.e., the parameters.
