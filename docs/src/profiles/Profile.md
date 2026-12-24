# Profile

Class.

| | |
| --- | --- |
| Source | `profiles.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

A frozen dataclass with the settings of a profile: `level` (the level of the logger `byron`), `hints` (the action of the warnings filter on [`ByronFriendlyWarning`](../user_messages/messaging/ByronFriendlyWarning.md), e.g., [`default`](../cli/default.md), `once` or `ignore`), `notebook_width` (the width of the output in a notebook when neither `JUPYTER_COLUMNS` nor `COLUMNS` is set; `None` leaves it as it is), and `mismatches` (the ways the profile may not suit the interpreter: pairs of a predicate, true on a mismatch, and the warning to show then). The module defines three instances in `PROFILES`: `notebook`, [`debug`](../logging/debug.md) and `production`. The predicates read the flags of `global_symbols` when called, so that tests can patch them.
