# ParameterIntegerABC

Class.

| | |
| --- | --- |
| Source | `classes/parameter.py` |
| Code last changed | `a9b88ab`, 2026-12-22, version 0.8a2.dev0 (feat(parameters)!: split numeric parameters into integer and float) |
| Page written | 2026-12-24 |


## Overview

Base class of the parameters whose value is an integer in a half-open range `[MIN, MAX)`. The classes are created by `byron.f.integer_parameter` and mutate with a creep, that is, by small steps of ±1. The class attributes are `TYPE`, `MIN` and `MAX`; the class adds no method of its own. It was split from the old `ParameterNumericABC`, as integers and floats mutate differently.
