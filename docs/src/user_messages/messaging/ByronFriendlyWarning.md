# ByronFriendlyWarning

Class.

| | |
| --- | --- |
| Source | `user_messages/messaging.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

A `SyntaxWarning` for the friendly suggestions about a likely mistake in the grammar (see [`syntax_warning_hint`](syntax_warning_hint.md)). The module installs a filter that shows it once per location, unless Python was given warning options (`-W`); it can be silenced with `warnings.filterwarnings('ignore', category=byron.ByronFriendlyWarning)`.
