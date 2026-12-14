# _check_out_degree

Private function, defined in `/src/byron/framework/framework.py`.

## Overview

The node check added by `bunch`: a bunch node is valid if its number of children in the structure tree lies in the half-open range `[min_, max_)`.

## Pseudocode

```text
return min_ ≤ view.out_degree < max_  # (1)
```

## Steps

1. Return whether the number of outgoing `FRAMEWORK` edges of the node (`NodeView.out_degree`, which is cached in the view) lies in the range.
