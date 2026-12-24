# float_array_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 22-Dec-2026 15:10:12 |
| **Commit** | [`a9b88ab`](https://github.com/cad-polito-it/byron/commit/a9b88ab9e9d4e497750d848bd2bc121c453d2dc6) *feat(parameters)!: split numeric parameters into integer and float* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Class factory: an array of `length` floats in `[min_, max_)`, with the value as the string of the floats joined by `sep` (a non-empty string, a space by default). It mutates as a float parameter, with a single standard deviation for all the elements, `sigma` when the array is drawn (see [`_float_array_parameter`](_float_array_parameter.md)). Paranoia checks require numbers with `min_ < max_`, a positive length, a non-empty separator and a positive sigma.

## Implementation

```python
def float_array_parameter(min_, max_, length, *, sep=' ', sigma=0.8):
    assert check_valid_type(min_, Number)
    assert check_valid_type(max_, Number)
    assert check_value_range(float(max_) - float(min_), min_=math.ulp(0.0))  # (i.e., min_ < max_)
    assert check_valid_type(length, SupportsInt)
    assert check_value_range(int(length), 1)
    assert check_valid_type(sep, str)
    assert check_valid_length(sep, 1)
    assert check_valid_type(sigma, Number)
    assert check_value_range(sigma, min_=math.ulp(0.0))  # (i.e., sigma > 0)
    return _float_array_parameter(float(min_), float(max_), int(length), sep, float(sigma))
```
