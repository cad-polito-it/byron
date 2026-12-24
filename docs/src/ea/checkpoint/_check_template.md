# _check_template

Function.

| | |
| --- | --- |
| Source | `ea/checkpoint.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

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
