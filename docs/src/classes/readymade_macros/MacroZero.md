# MacroZero

Class.

| | |
| --- | --- |
| Source | `classes/readymade_macros.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

The macro of node zero, the header of the phenotype: a comment line `Automagically written by Byron v<version>` followed by the date and the time of the dump (taken when the text is read). It has no parameters, it is always valid, and its entropy symbol is its class. The comment is the `_comment` extra parameter of the framework.

## text

A property: the template plus ` on <dd-Mon-yyyy> at <HH:MM:SS>`.

```python
@property
def text(self) -> str:
    now = datetime.today()
    return self.TEXT + f" on {now:%d-%b-%Y} at {now:%H:%M:%S}"
```

## valid

A property: always `True`.

## shannon

A property: the hash of the class, as a list.
