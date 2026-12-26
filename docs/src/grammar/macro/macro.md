# macro

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/macro.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/macro.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Class factory: returns the class of a macro, a fragment of text with variable elements, the parameters, written in curly brackets, e.g., `"My name is {surname}, {name} {surname}"`. Parameters are keyword arguments that are classes of parameters ([`integer_parameter`](../parameter/integer_parameter.md), [`choice_parameter`](../parameter/choice_parameter.md), …), or strings, which are parameters with a fixed value ([`as_parameter`](../parameter/as_parameter.md)); `x=P1 | P2` is a parameter that is either `P1` or `P2` ([`alternative`](../frame/alternative.md)). Names starting with `_` are extra parameters of the macro instead. Text and parameters are eventually parsed by `str.format()`, so the Format Specification Mini-Language may be used.

With `safe_format=True` unknown placeholders in the text are ignored, which helps when the text holds literal braces (e.g., JSON). Known ones may have a conversion and a format specification (`{v:#x}`), but not an attribute or a nested specification, which are left as they are (see [`Macro.dump`](../../classes/macro/Macro.md)). The same arguments give the same class ([`_macro`](_macro.md) is cached), unless an extra parameter is unhashable, e.g. `_foo=[1]`: then the cache is skipped and every call gives a new class. Paranoia checks reject a text that is not a string, an invalid parameter name, and a parameter that is neither a parameter class nor a string.

## Pseudocode

```text
assert text is a string                                           # [1]
for (name, value) in parameters:                                  # [2]
    if name does not start with '_': assert valid name; macro parameter as_parameter(value)   # [2]
    else: extra parameter                                         # [2]
sort both lists; types ← types of the extra parameter values      # [3]
factory ← _macro, or uncached _macro if extra is unhashable       # [4]
return factory(text, macro_parameters, extra, types, safe_format) # [5]
```

## Implementation

```python
def macro(text: str, *, safe_format: bool = False, **parameters: Any) -> type[Macro]:
    # [step 1]
    assert check_valid_type(text, str)
    macro_parameters = list()
    extra_parameters = list()
    # [step 2]
    for n, p in parameters.items():
        if n[0] != "_":
            assert Macro.is_name_valid(n), f"{PARANOIA_VALUE_ERROR}: invalid parameter name: {n!r}"
            # NOTE[GX]: a string is a fixed parameter (25-dec-2026)
            macro_parameters.append((n, as_parameter(p)))
        else:
            extra_parameters.append((n, p))

    # [step 3]
    extra_parameters = tuple(sorted(extra_parameters))
    types = tuple(type(v) for _, v in extra_parameters)
    # [step 4]
    # NOTE[GX]: fix L22, the cache raised `TypeError` on an unhashable extra
    # parameter, which frames accept: such a macro is not cached (26-dec-2026)
    factory = _macro
    try:
        hash(extra_parameters)
    except TypeError:
        factory = _macro.__wrapped__
    # [step 5]
    return factory(text, tuple(sorted(macro_parameters)), extra_parameters, types, safe_format)
```
