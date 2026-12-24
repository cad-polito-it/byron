# Profile

| 🖌️ |  |
| --- | --- |
| **Source** | [`profiles.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/profiles.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A frozen dataclass with the settings of a profile: `level` (the level of the logger `byron`), `hints` (the action of the warnings filter on [`ByronFriendlyWarning`](../user_messages/messaging/ByronFriendlyWarning.md), e.g., [`default`](../cli/default.md), `once` or `ignore`), `notebook_width` (the width of the output in a notebook when neither `JUPYTER_COLUMNS` nor `COLUMNS` is set; `None` leaves it as it is), and `mismatches` (the ways the profile may not suit the interpreter: pairs of a predicate, true on a mismatch, and the warning to show then). The module defines three instances in `PROFILES`: `notebook`, [`debug`](../logging/debug.md) and `production`. The predicates read the flags of `global_symbols` when called, so that tests can patch them.
