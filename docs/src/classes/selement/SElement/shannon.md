> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElement.shannon

Abstract property of `SElement`, defined in `src/byron/classes/selement.py`.

## Overview

The list of integer symbols that the element contributes to the "message" of an individual, used to compute entropy. The base implementation raises `NotImplementedError`; frames and macros return the hash of their class.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`; subclasses override it.
