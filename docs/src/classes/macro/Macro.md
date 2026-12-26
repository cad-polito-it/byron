# Macro

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/macro.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/macro.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

The base class of all the macros: the syntactic elements that make the text of an individual. A macro class has a `TEXT` template, a dictionary of `PARAMETERS` (name to class of parameter), `EXTRA_PARAMETERS` and a flag `SAFE_FORMAT`. If `SAFE_FORMAT` is true the text is filled with a regular expression that replaces only the placeholders of known parameters, with their conversion and format specification if any (`{v:#x}`), so that literal braces (e.g., JSON content) are safe; otherwise it uses `str.format`, which raises `KeyError` on an unknown placeholder. The classes are made by the grammar (`byron.g.macro`, `byron.g.bnf`). It derives from [`SElement`](../selement/SElement.md) and [`Paranoid`](../paranoid/Paranoid.md).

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

Fills the template with the values of the parameters (a [`ValueBag`](../value_bag/ValueBag.md), in paranoia mode checked). With `SAFE_FORMAT` only the placeholders of known names are replaced: `{v}`, `{v!r}` or `{v:#x}`. One with a specification that is not valid for the value is likely literal text, such as `{v: "x"}`, and is left as it is, as are attributes (`{_node.type_}`) and nested specifications (`{v:{w}}`). Otherwise `str.format` is used.

### Pseudocode

```text
assert parameters is a ValueBag                                                    # [1]
if SAFE_FORMAT:                                                                    # [2]
    replace each {name}, {name!conv} or {name:spec} with name in parameters        # [2]
    leave the others, and those whose spec is not valid for the value              # [2]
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
            if match.group(1) in parameters:
                try:
                    return match.group(0).format(**parameters)
                # NOTE[GX]: Required for Python 3.13 compatibility
                # (26-dec-2026)
                except (TypeError, ValueError):
                    # not a specification for this value, thus likely
                    # literal text, such as {v: "x"}
                    pass
            # not a known parameter: return the original brace expression unchanged
            return match.group(0)

        # {identifier} patterns, with a valid Python identifier, an optional
        # conversion and an optional format specification
        pattern = r'\{([a-zA-Z_][a-zA-Z0-9_]*)(?:![rsa])?(?::[^{}]*)?\}'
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
