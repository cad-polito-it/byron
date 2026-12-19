> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.generate_new_key

Static method of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Returns a new parameter key from a process-wide counter. Keys identify parameters and, for structural parameters, the key of their `LINK` edge in the genome multigraph. Checkpoints save the counter, and loading one moves it past the saved value and the loaded ids (`Population.to_json`, `Population.from_json`).

## Pseudocode

```text
return IDS.next('parameter')      # (1)
```

## Steps

1. Return the next parameter key of the process, from `IDS` (`src/byron/classes/ids.py`); the first one is 1. Before 17-Dec-2026 the counter was a private attribute of `ParameterABC`.
