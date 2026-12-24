# _template

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/checkpoint.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/checkpoint.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the name template of a checkpoint, once checked. A `None` name stands for the global option `$checkpoint_file`, or for `checkpoint_{generation}.json` if that is unset. Used by [`save_checkpoint`](save_checkpoint.md) and [`load_checkpoint`](load_checkpoint.md); it raises [`ByronError`](../../user_messages/exception/ByronError.md) through [`_check_template`](_check_template.md).

## Pseudocode

```text
template ← str(filename)                                  # [1]
if filename = None: template ← option $checkpoint_file, or the default   # [1]
_check_template(template)                                 # [2]
return template                                           # [3]
```

## Implementation

{% raw %}
```python
def _template(filename: str | Path | None) -> str:
    # [step 1]
    # None means the global option, then the default name
    template = str(DEFAULT_OPTIONS.get('$checkpoint_file') or DEFAULT_CHECKPOINT_FILE if filename is None else filename)
    # [step 2]
    # raises ByronError for a malformed template or an unknown symbol
    _check_template(template)
    # [step 3]
    return template
```
{% endraw %}
