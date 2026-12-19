> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.run_paranoia_checks

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

Checks the consistency of a fitness value, in paranoia mode, as `assert fitness.run_paranoia_checks()`. A plain fitness has nothing to check, so it always returns `True`; subclasses may add their own checks. Before 18-Dec-2026 it called `super().run_paranoia_checks()`, which raised `AttributeError`, since `Paranoid` is no longer a base class of `FitnessABC` (known bug L9).

## Pseudocode

```text
return True  # (1)
```

## Steps

1. There is nothing to check: return `True`.
