# Info

Class.

| | |
| --- | --- |
| Source | `classes/readymade_macros.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

A ready-made macro that dumps information on the system as comments: the versions of Byron, Python and NetworkX, the system and the machine, through the `_byron` view ([`Byron`](../byron/Byron.md)). It has no parameters and is always valid; its entropy symbol is its class.

## valid

A property: always `True`.

## shannon

A property: the hash of the class, as a list.
