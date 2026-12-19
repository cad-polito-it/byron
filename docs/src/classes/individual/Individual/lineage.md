> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.lineage

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

The lineage of the individual: the operator that created it and its parents, as weak proxies. It is `None` for an individual built by hand, set by the genetic operator wrapper for offspring, and `Lineage(None, (parent,))` for a bare clone.

## Pseudocode

```text
return self._lineage  # (1)
```

## Steps

1. Return `_lineage`.
