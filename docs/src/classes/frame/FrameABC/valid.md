> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FrameABC.valid

Property of `FrameABC`, defined in `src/byron/classes/frame.py`.

## Overview

A placeholder for the validity of a frame instance, marked `TODO`: it is always `True`. The real checks on frames are node checks (`SElement.is_valid`), added by the factories to the frame classes.

## Pseudocode

```text
return True  # (1)
```

## Steps

1. Return `True`.
