# set_global_option

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/defaults.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/defaults.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Sets the global default of a framework option in `DEFAULT_OPTIONS`. Names start with a dollar sign (`$dump_node_info`, `$dump_header`, `$stripped`, `$checkpoint_file`, …); the options are booleans, except `$checkpoint_file`, which is a file name, a template of the symbols of `byron.ea.CHECKPOINT_SYMBOLS`, or `None` for no checkpoints. A name that does not match fails a paranoia check.

## Pseudocode

```text
assert key matches \$[a-z_0-9]+    # [1]
DEFAULT_OPTIONS[key] ← value       # [2]
```

## Implementation

```python
def set_global_option(key: str, value: Any) -> None:
    # [step 1]
    assert re.fullmatch(r'\$[a-z_0-9]+', key), f"{PARANOIA_VALUE_ERROR}: Invalid option name {key}"
    # [step 2]
    DEFAULT_OPTIONS[key] = value
```
