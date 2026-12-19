> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _array_parameter_str

Private function decorated with `@functools.cache`, defined in `src/byron/framework/parameter.py`.

## Overview

Creates the class of a parameter whose value is a fixed-length string of symbols, each a one-character string, joined by `sep`. The list of symbols is kept in `_raw_value`, so that a partial mutation can change only some of them. The correctness check splits the value on the separator, if there is one (until 17-Dec-2026 it checked the joined string, and with a separator every value was invalid, known bug M5).

## Pseudocode

```text
class T(ParameterArrayABC):                                                    # (1)
    DIGITS ← symbols;  LENGTH ← length;  SEP ← sep                             # (1)
    __init__(): ParameterABC.__init__();  _raw_value ← None                    # (1)
    is_correct(obj): S ← obj.split(sep) if sep else obj                        # (2)
                     return len(S) = length and every item of S ∈ symbols       # (2)
    run_paranoia_checks(): assert is_correct(value);  chain to parent          # (2)
    mutate(s):                                                                 # (3)
        if s = 1: _raw_value ← [choice(symbols) for 1 … length]                # (3)
        else: _raw_value ← [choice(symbols) if boolean(s) else old for old in _raw_value]  # (3)
        value ← join(_raw_value, sep)                                          # (4)
name T 'Array[symbolsｘlength]'                                                # (5)
return T                                                                       # (5)
```

## Steps

1. Create a subclass of `ParameterArrayABC` with the symbols, the length and the separator, starting without symbols.
2. A value is correct if it has exactly `length` symbols, all among the given ones: with a separator, the symbols are the parts between separators; without, the characters.
3. `mutate(1)` draws every symbol; a smaller strength redraws each symbol with probability `strength` and keeps the others. A partial mutation of an uninitialized parameter fails, since there are no symbols yet.
4. Set the value, through the checked setter, to the symbols joined by the separator.
5. Name the class after the symbols and the length, and return it.
