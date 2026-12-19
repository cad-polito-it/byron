> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _check_out_degree

Private function, defined in `src/byron/framework/framework.py`.

## Overview

The node check added by `bunch`: a bunch node is valid if its number of children in the structure tree lies in the half-open range `[min_, max_)`.

## Pseudocode

```text
return min_ ≤ view.out_degree < max_  # (1)
```

## Steps

1. Return whether the number of outgoing `FRAMEWORK` edges of the node (`NodeView.out_degree`, which is cached in the view) lies in the range.
