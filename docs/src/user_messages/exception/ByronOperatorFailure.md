# ByronOperatorFailure

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/exception.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/exception.py) |
| **Code time** | 14-Aug-2023 11:30:04 |
| **Commit** | [`d918f0e`](https://github.com/cad-polito-it/byron/commit/d918f0e809a607b25a1b939ae5455b2fbb2d40fa) *0.1.dev10* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

A [`ByronException`](ByronException.md) raised by a genetic operator that cannot generate a valid individual. The `@genetic_operator` wrapper catches it and counts the operator call as an abort, with the message of the exception as the reason; any other exception reaches the caller.
