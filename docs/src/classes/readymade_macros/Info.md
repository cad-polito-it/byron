# Info

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/readymade_macros.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/readymade_macros.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A ready-made macro that dumps information on the system as comments: the versions of Byron, Python and NetworkX, the system and the machine, through the `_byron` view ([`Byron`](../byron/Byron.md)). It has no parameters and is always valid; its entropy symbol is its class.

## valid

A property: always `True`.

## shannon

A property: the hash of the class, as a list.
