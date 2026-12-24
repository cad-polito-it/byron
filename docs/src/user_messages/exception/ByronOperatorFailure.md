# ByronOperatorFailure

Class.

| | |
| --- | --- |
| Source | `user_messages/exception.py` |
| Code last changed | `d918f0e`, 2023-08-14, version 0.1.dev11 (0.1.dev10) |
| Page written | 2026-12-24 |

## Overview

A [`ByronException`](ByronException.md) raised by a genetic operator that cannot generate a valid individual. The `@genetic_operator` wrapper catches it and counts the operator call as an abort, with the message of the exception as the reason; any other exception reaches the caller.
