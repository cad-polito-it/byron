> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# StopperABC.stop

Abstract method of `StopperABC`, defined in `src/byron/classes/ea_stopper.py`.

## Overview

Decides whether the evolution should stop, given the current population; subclasses must override it. The base implementation raises `NotImplementedError`.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`. A concrete stopper returns `True` to stop the run, `False` to continue.
