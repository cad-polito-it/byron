# _State

Class.

| | |
| --- | --- |
| Source | `profiles.py` |
| Code last changed | `9eeb930`, 2026-12-19, version 0.8a1.dev68 (feat(profiles): add profiles for notebook, debug and production) |
| Page written | 2026-12-24 |

## Overview

A dataclass holding the state of the profiles: the name of the profile applied last, whether `auto` picked it, and whether the warnings on the paranoia checks and on the missing packages have already been shown (they are shown once). The module keeps one instance, `_state`.
