> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _array_parameter_range

Private function decorated with `@functools.cache`, defined in `src/byron/framework/parameter.py`.

## Overview

Creates the class of a parameter whose value is a fixed-length list of integers in `[min_, max_)`, rendered as a string joined by `sep`. The integers are kept in `_raw_value`, so that a partial mutation can change only some of them. The correctness check ignores the length (L20).

## Pseudocode

```text
class T(ParameterArrayABC):                                                       # (1)
    RANGE ← (min_, max_);  LENGTH ← length;  SEP ← sep                            # (1)
    __init__(): ParameterABC.__init__();  _raw_value ← None                       # (1)
    is_correct(obj): return all(min_ ≤ int(e) < max_ for e in obj.split(sep))     # (2)
    run_paranoia_checks(): assert is_correct(value);  chain to parent             # (2)
    mutate(s):                                                                    # (3)
        if s = 1: _raw_value ← [random_int(min_, max_) for 1 … length]            # (3)
        else:                                                                     # (3)
            _raw_value ← [random_int(min_, max_) if boolean(s) else old for old in _raw_value]  # (3)
            value ← join(str of _raw_value, sep)                                  # (4) assigned twice
        value ← join(str of _raw_value, sep)                                      # (4)
name T 'Array[range(min_, max_)]ｘlength]'                                        # (5)
return T                                                                          # (5)
```

## Steps

1. Create a subclass of `ParameterArrayABC` with the range, the length and the separator, starting without values.
2. A value is correct if every element obtained by splitting it on the separator is an integer in the range; the number of elements is not checked, and a non-integer element raises `ValueError`.
3. `mutate(1)` draws every integer; a smaller strength redraws each with probability `strength` and keeps the others.
4. Set the value, through the checked setter, to the integers joined by the separator; on a partial mutation the same value is assigned twice.
5. Name the class after the range and the length (the name has an unbalanced bracket), and return it.
