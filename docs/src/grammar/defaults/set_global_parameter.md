# set_global_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/defaults.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/defaults.py) |
| **Code time** | 20-Dec-2026 11:35:58 |
| **Commit** | [`cba49b4`](https://github.com/cad-polito-it/byron/commit/cba49b497dced24ed1feae3319ef4f47ddf2f112) *feat(framework)!: cast strings to Auto# macros, default first_macro by target* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Sets the global default of a grammar parameter in `DEFAULT_EXTRA_PARAMETERS`. Names start with an underscore and are lowercase words (`_comment`, [`_label`](../signature/_label.md), `_text_before_node`, `_text_after_node`, `_text_before_macro`, `_text_after_macro`, `_text_before_frame`, `_text_after_frame`); the values of `_label` and of the `_text_*` parameters are format strings, filled when the node is written: they may use variables such as the node (`{_node}`), and literal braces are doubled ({% raw %}`{{`{% endraw %}). The other values are written as they are. A macro or frame overrides it locally with a keyword argument, or a frame with `extra_parameters`. A name that does not match fails a paranoia check.

## Pseudocode

```text
assert key matches _[a-z_0-9]+     # [1]
DEFAULT_EXTRA_PARAMETERS[key] ← value   # [2]
```

## Implementation

```python
def set_global_parameter(key: str, value: Any) -> None:
    # [step 1]
    assert re.fullmatch(r'_[a-z_0-9]+', key), f"{PARANOIA_VALUE_ERROR}: Invalid key name {key}"
    # [step 2]
    DEFAULT_EXTRA_PARAMETERS[key] = value
```
