# SELF

Class.

| | |
| --- | --- |
| Source | `classes/readymade_frames.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

A frame that is the placeholder for the BNF frame: in the grammar written with `byron.f.bnf`, it stands for the rule being defined, so that rules may be recursive. The class has no code of its own; after the definition, `SELF._patch_info()` sets its names and tags.
