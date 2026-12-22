# float_array_parameter

Factory function, defined in `src/byron/framework/parameter.py`.

## Overview

Returns the class of a parameter that holds a fixed-length array of floats in the half-open range `[min_, max_)`, written as a string of floats joined by `sep` (a space by default). It mutates as a float parameter, as in an evolution strategy, with a single standard deviation for all the elements, `sigma` (0.8 by default) when the array is drawn. Equal arguments return the same class. Its parameters are the candidates of `parameter_mutation_float_array`, not of `parameter_mutation_array`.

## Pseudocode

```text
assert min_ and max_ are Numbers, and min_ < max_                               # (1)
assert length is an int ≥ 1                                                     # (1)
assert sep is a non-empty str;  assert sigma is a Number > 0                    # (1)
return _float_array_parameter(float(min_), float(max_), int(length), sep, float(sigma))  # (2)
```

## Steps

1. In paranoia mode, check the arguments: the range must not be empty, and the separator must not be empty, since the floats could not be told apart. `sigma > 0` is checked as `sigma ≥ math.ulp(0.0)`, the smallest positive float.
2. Convert the arguments and return the cached class.
