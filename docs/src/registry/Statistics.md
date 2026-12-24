# Statistics

Class.

| | |
| --- | --- |
| Source | `registry.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

A dataclass that keeps the statistics of a genetic operator: `calls`, `aborts`, `offspring` (valid individuals created), and, once the offspring are evaluated, `failures` and `successes` (calls, not individuals: a call counts one success or failure at most, through its [`Brood`](../classes/individual/Brood.md)). It is a [`Jsonable`](../classes/jsonable/Jsonable.md), so that it is saved in checkpoints, and the `@genetic_operator` wrapper updates it.

## to\_json

The five counters as JSON-able data.

```python
def to_json(self) -> dict:
    return {k: getattr(self, k) for k in ('calls', 'aborts', 'offspring', 'failures', 'successes')}
```

## from\_json

Sets each saved counter as an attribute.

```python
def from_json(self, data: dict) -> None:
    for key, value in data.items():
        setattr(self, key, value)
```

## nice

A static method: a count with its noun, e.g., `no calls`, `1 call`, `1,234 calls`; `plural` is for the nouns that do not take an `s`, such as `offspring`.

```python
@staticmethod
def nice(number: int, tag: str, plural: str | None = None) -> str:
    # NOTE[CC]: `plural` for the nouns that do not take an 's', as
    # 'offspring' (22-dec-2026)
    plural = plural or f"{tag}s"
    if number == 0:
        return f"no {plural}"
    elif number == 1:
        return f"1 {tag}"
    else:
        return f"{number:,} {plural}"
```

## \_\_str\_\_

Describes the calls, aborts and offspring with `nice`, adds 😱 if every call aborted, and the successes (👍) and failures (👎) if there are any.

```python
def __str__(self) -> str:
    return (
        Statistics.nice(self.calls, "call")
        + "; "
        + Statistics.nice(self.aborts, "abort")
        + "; "
        + Statistics.nice(self.offspring, "offspring", "offspring")
        + (' (😱)' if self.calls == self.aborts else '')
        + (f' (👍{self.successes:,} 👎{self.failures:,})' if self.successes or self.failures else '')
    )
```
