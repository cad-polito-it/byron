# MacroZero

Class.

| | |
| --- | --- |
| Source | `classes/readymade_macros.py` |
| Code last changed | `6a2f294`, 2026-12-17, version 0.8a1.dev68 (feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more) |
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
