# SELF

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/readymade_frames.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/readymade_frames.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A frame that is the placeholder for the BNF frame: in the grammar written with `byron.f.bnf`, it stands for the rule being defined, so that rules may be recursive. The class has no code of its own; after the definition, `SELF._patch_info()` sets its names and tags.
