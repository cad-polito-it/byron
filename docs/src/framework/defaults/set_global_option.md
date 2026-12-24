# set_global_option

Function.

| | |
| --- | --- |
| Source | `framework/defaults.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |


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
