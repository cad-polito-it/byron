# SELF

Class.

| | |
| --- | --- |
| Source | `classes/readymade_frames.py` |
| Code last changed | `1178780`, 2023-08-11, version 0.0a1.dev2 (Initial release) |
| Page written | 2026-12-24 |

## Overview

A frame that is the placeholder for the BNF frame: in the grammar written with `byron.f.bnf`, it stands for the rule being defined, so that rules may be recursive. The class has no code of its own; after the definition, `SELF._patch_info()` sets its names and tags.
