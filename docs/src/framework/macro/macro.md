# macro

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/macro.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/macro.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Class factory: returns the class of a macro, a fragment of text with variable elements, the parameters, written in curly brackets, e.g., `"My name is {surname}, {name} {surname}"`. Parameters are keyword arguments that are classes of parameters ([`integer_parameter`](../parameter/integer_parameter.md), [`choice_parameter`](../parameter/choice_parameter.md), …), or strings, which are parameters with a fixed value ([`as_parameter`](../parameter/as_parameter.md)); `x=P1 | P2` is a parameter that is either `P1` or `P2` ([`alternative`](../framework/alternative.md)). Names starting with `_` are extra parameters of the macro instead. Text and parameters are eventually parsed by `str.format()`, so the Format Specification Mini-Language may be used.

With `safe_format=True` unknown placeholders in the text are ignored, which helps when the text holds literal braces (e.g., JSON). The same arguments give the same class ([`_macro`](_macro.md) is cached). Paranoia checks reject a text that is not a string, an invalid parameter name, and a parameter that is neither a parameter class nor a string.

## Pseudocode

```text
assert text is a string                                           # [1]
for (name, value) in parameters:                                  # [2]
    if name does not start with '_': assert valid name; macro parameter as_parameter(value)   # [2]
    else: extra parameter                                         # [2]
sort both lists; types ← types of the extra parameter values      # [3]
return _macro(text, macro_parameters, extra, types, safe_format)  # [4]
```

## Known bugs

- **L22** (Low): an unhashable extra parameter, e.g. `_foo=[1]`, raises `TypeError` from `lru_cache` instead of a message about the parameter.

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
            # NOTE[CC]: a string is a fixed parameter (25-dec-2026)
            macro_parameters.append((n, as_parameter(p)))
        else:
            extra_parameters.append((n, p))

    # [step 3]
    extra_parameters = tuple(sorted(extra_parameters))
    types = tuple(type(v) for _, v in extra_parameters)
    # [step 4]
    return _macro(text, tuple(sorted(macro_parameters)), extra_parameters, types, safe_format)
```
