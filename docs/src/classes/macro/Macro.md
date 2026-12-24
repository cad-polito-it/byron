# Macro

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/macro.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/macro.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

The base class of all the macros: the syntactic elements that make the text of an individual. A macro class has a `TEXT` template, a dictionary of `PARAMETERS` (name to class of parameter), `EXTRA_PARAMETERS` and a flag `SAFE_FORMAT`. If `SAFE_FORMAT` is true the text is filled with a regular expression that replaces only the placeholders of known parameters, so that literal braces (e.g., JSON content) are safe; otherwise it uses `str.format`, which raises `KeyError` on an unknown placeholder. The classes are made by the framework (`byron.f.macro`, `byron.f.bnf`). It derives from [`SElement`](../selement/SElement.md) and [`Paranoid`](../paranoid/Paranoid.md).

## Known bugs

- **L19** (Low): with `safe_format=True` only `{name}` is recognized, so a placeholder with a format specification such as `{v:#x}` is left verbatim in the phenotype.

## \_\_init\_\_

Calls the parent constructor.

## is\_correct

A pedantic check of a [`NodeView`](../node_view/NodeView.md) against the macro: it is a placeholder that always returns `True`.

## text

A property: the template of the macro.

## parameter\_types

A property: the dictionary of the parameter classes.

## shannon

A property: the symbols of the macro for the entropy of the population, i.e., the hash of its class.

## dump

Fills the template with the values of the parameters (a [`ValueBag`](../value_bag/ValueBag.md), in paranoia mode checked). With `SAFE_FORMAT` only the known `{identifier}` placeholders are replaced; otherwise `str.format` is used.

### Pseudocode

```text
assert parameters is a ValueBag                                                    # [1]
if SAFE_FORMAT:                                                                    # [2]
    replace each {identifier} that is a key of parameters with its str; leave the others   # [2]
else: return text.format(**parameters)                                             # [3]
```

### Implementation

```python
def dump(self, parameters: ValueBag) -> str:
    # [step 1]
    # paranoia only
    assert check_valid_type(parameters, ValueBag)

    if self.SAFE_FORMAT:
        # [step 2]
        # regex-based substitution replaces only the valid parameter
        # placeholders, avoiding KeyError when the text has literal braces
        def replace_param(match: re.Match[str]) -> str:
            key = match.group(1)
            if key in parameters:
                return str(parameters[key])
            # not a known parameter: return the original brace expression unchanged
            return match.group(0)

        # {identifier} patterns, with a valid Python identifier
        pattern = r'\{([a-zA-Z_][a-zA-Z0-9_]*)\}'
        return re.sub(pattern, replace_param, self.text)
    else:
        # [step 3]
        # standard str.format(): KeyError on unknown placeholders
        return self.text.format(**parameters)
```

## is\_name\_valid

A static method: tells whether a name is a string that is a valid user parameter name (`USER_PARAMETER`).

```python
@staticmethod
def is_name_valid(name: str) -> bool:
    if not isinstance(name, str):
        return False
    return bool(USER_PARAMETER.fullmatch(name))
```
