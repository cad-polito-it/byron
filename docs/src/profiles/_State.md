# _State

Class.

| | |
| --- | --- |
| Source | `profiles.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

A dataclass holding the state of the profiles: the name of the profile applied last, whether `auto` picked it, and whether the warnings on the paranoia checks and on the missing packages have already been shown (they are shown once). The module keeps one instance, `_state`.
