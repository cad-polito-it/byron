> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Statistics.to_json

Method of `Statistics`, defined in `src/byron/registry.py`.

## Overview

Returns the counters of a genetic operator as JSON-able data: calls, aborts, offspring, failures and successes. Checkpoints save them, so that the `Estimator` of a resumed run sees the same statistics.

## Pseudocode

```text
return {k: self.k for k in (calls, aborts, offspring, failures, successes)}  # (1)
```

## Steps

1. Return the five counters by name.
