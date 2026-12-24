# _check_template

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/checkpoint.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/checkpoint.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Checks that the name of a checkpoint is a template made of known symbols (`CHECKPOINT_SYMBOLS`). Raises [`ByronError`](../../user_messages/exception/ByronError.md) if the template is malformed, e.g., an unbalanced brace, or names an unknown symbol; the message suggests doubling the braces for literal ones. Used by [`_template`](_template.md) and [`Checkpointer.__init__`](Checkpointer.md).

## Pseudocode

```text
try: unknown ← {f ∈ _fields(template) : f ∉ CHECKPOINT_SYMBOLS}     # [1]
on ValueError: fail "malformed name"                                  # [2]
if unknown ≠ ∅: fail "unknown symbol"                                 # [3]
```

## Implementation

{% raw %}
```python
def _check_template(template: str) -> None:
    try:
        # [step 1]
        unknown = [f for f in _fields(template) if f not in CHECKPOINT_SYMBOLS]
    except ValueError as problem:
        # [step 2]
        # Formatter.parse found a malformed template
        raise ByronError(
            f"Checkpoint: Malformed name {template!r}: {problem} — write '{{{{' and '}}}}' for literal braces"
        ) from None
    # [step 3]
    # only the first unknown symbol is reported
    if unknown:
        raise ByronError(
            f"Checkpoint: Unknown symbol {{{unknown[0]}}} in the name {template!r}: expected one of "
            + ', '.join(CHECKPOINT_SYMBOLS)
            + " — write '{{' and '}}' for literal braces"
        )
```
{% endraw %}
