# MacroBunch

Class.

| | |
| --- | --- |
| Source | `classes/frame.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

An empty class that marks the frames of type "MacroBunch", made by the [`bunch`](../../framework/framework/bunch.md) factory function when its elements are macros. The class attribute `SEPARATOR` is the string inserted between the child elements when the phenotype is dumped (`None` for none). The size of a bunch (`SIZE`, a half-open range) is what `growable` and `shrinkable` of [`select_nodes`](../../tools/selector/select_nodes.md) look at, and the operators of `macro_bunch_xovers` and `mutations` work on its children.
