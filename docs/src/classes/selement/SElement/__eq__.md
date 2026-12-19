> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElement.__eq__

Method of `SElement`, defined in `src/byron/classes/selement.py`.

## Overview

Syntactic element instances compare by identity: each node of a genome has its own instance, and two instances are equal only if they are the same object. As a consequence, genomes compared attribute by attribute (as in `Individual.__eq__`) never match unless they share their selements.

## Pseudocode

```text
return id(self) = id(other)  # (1)
```

## Steps

1. Return whether the two objects are the same.
