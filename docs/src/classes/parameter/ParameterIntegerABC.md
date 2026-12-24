# ParameterIntegerABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 22-Dec-2026 15:10:12 |
| **Commit** | [`a9b88ab`](https://github.com/cad-polito-it/byron/commit/a9b88ab9e9d4e497750d848bd2bc121c453d2dc6) *feat(parameters)!: split numeric parameters into integer and float* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Base class of the parameters whose value is an integer in a half-open range `[MIN, MAX)`. The classes are created by [`byron.f.integer_parameter`](../../framework/parameter/integer_parameter.md) and mutate with a creep, that is, by small steps of ±1. The class attributes are `TYPE`, `MIN` and `MAX`; the class adds no method of its own. It was split from the old `ParameterNumericABC`, as integers and floats mutate differently.
