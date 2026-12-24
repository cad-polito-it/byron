# Info

Class.

| | |
| --- | --- |
| Source | `classes/readymade_macros.py` |
| Code last changed | `27bb2a6`, 2023-08-21, version 0.8a1.dev7 (Add entropy) |
| Page written | 2026-12-24 |

## Overview

A ready-made macro that dumps information on the system as comments: the versions of Byron, Python and NetworkX, the system and the machine, through the `_byron` view ([`Byron`](../byron/Byron.md)). It has no parameters and is always valid; its entropy symbol is its class.

## valid

A property: always `True`.

## shannon

A property: the hash of the class, as a list.
