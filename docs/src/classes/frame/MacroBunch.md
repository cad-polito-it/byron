# MacroBunch

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/frame.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/frame.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

An empty class that marks the frames of type "MacroBunch", made by the [`bunch`](../../framework/framework/bunch.md) factory function when its elements are macros. The class attribute `SEPARATOR` is the string inserted between the child elements when the phenotype is dumped (`None` for none). The size of a bunch (`SIZE`, a half-open range) is what `growable` and `shrinkable` of [`select_nodes`](../../tools/selector/select_nodes.md) look at, and the operators of `macro_bunch_xovers` and `mutations` work on its children.
