# ByronFriendlyWarning

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/messaging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/messaging.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A `SyntaxWarning` for the friendly suggestions about a likely mistake in the grammar (see [`syntax_warning_hint`](syntax_warning_hint.md)). The module installs a filter that shows it once per location, unless Python was given warning options (`-W`); it can be silenced with `warnings.filterwarnings('ignore', category=byron.ByronFriendlyWarning)`.
