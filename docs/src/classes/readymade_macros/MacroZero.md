# MacroZero

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/readymade_macros.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/readymade_macros.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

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
