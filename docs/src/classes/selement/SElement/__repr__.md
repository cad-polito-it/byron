> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElement.__repr__

Method of `SElement`, defined in `src/byron/classes/selement.py`.

## Overview

Represents a syntactic element instance by its tags and its class name, joined by dots, and its memory address, e.g. `<byron.framework.Macro❬add#1❭ at 0x10a2b3c40>`.

## Pseudocode

```text
L ← list(class.BYRON_CLASS_TAGS) + [repr(class)]           # (1)
return '<' + join(L, '.') + ' at ' + hex(id(self)) + '>'   # (2)
```

## Steps

1. List the tags of the class and its display name.
2. Return them joined by dots, with the hexadecimal address of the object.
