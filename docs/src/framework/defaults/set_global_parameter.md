# set_global_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/defaults.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/defaults.py) |
| **Code time** | 20-Dec-2026 11:35:58 |
| **Commit** | [`cba49b4`](https://github.com/cad-polito-it/byron/commit/cba49b497dced24ed1feae3319ef4f47ddf2f112) *feat(framework)!: cast strings to Auto# macros, default first_macro by target* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Sets the global default of a framework parameter in `DEFAULT_EXTRA_PARAMETERS`. Names start with an underscore and are lowercase words (`_comment`, [`_label`](../signature/_label.md), `_text_before_node`, `_text_after_node`, `_text_before_macro`, `_text_after_macro`, `_text_before_frame`, `_text_after_frame`); values are format strings that may use variables such as the node. A macro or frame overrides it locally with a keyword argument, or a frame with `extra_parameters`. A name that does not match fails a paranoia check.

## Pseudocode

```text
assert key matches _[a-z_0-9]+     # [1]
DEFAULT_EXTRA_PARAMETERS[key] ← value   # [2]
```

## Known bugs

- **L17** (Low): the old docstring says that the parameters are f-strings that may contain variables, but only some are formatted when dumped (reproduced for `_text_before_macro`).

## Implementation

```python
def set_global_parameter(key: str, value: Any) -> None:
    # [step 1]
    assert re.fullmatch(r'_[a-z_0-9]+', key), f"{PARANOIA_VALUE_ERROR}: Invalid key name {key}"
    # [step 2]
    DEFAULT_EXTRA_PARAMETERS[key] = value
```
