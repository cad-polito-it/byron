> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Statistics.from_json

Method of `Statistics`, defined in `src/byron/registry.py`.

## Overview

Restores the counters saved by `to_json`, in place. Any key in the data becomes an attribute, without checks.

## Pseudocode

```text
for (k, v) in data: self.k ← v  # (1)
```

## Steps

1. Set each saved value as an attribute of the same name; unknown keys are set too, and missing counters keep their current values.
