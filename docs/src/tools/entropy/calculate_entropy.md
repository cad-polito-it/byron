# calculate_entropy

Function.

| | |
| --- | --- |
| Source | `tools/entropy.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

Returns the Shannon entropy (natural logarithm) of the symbols in a set of messages, where each message is a sequence of integers and a symbol counts once per message, however many times it occurs in it. The more the messages differ, the higher the entropy; identical messages give the entropy of a single one. [`Population.entropy`](../../classes/population/Population.md) uses it for the entropy shown in the logs (see the known bug about it in `extras/known-bugs.md`).

## Pseudocode

```text
cnt ← Counter()                                         # [1]
for m ∈ messages: cnt[k] += 1 for each distinct k ∈ m  # [2]
tot ← Σ cnt                                             # [3]
return −Σ (c / tot) · ln(c / tot) for c ∈ cnt           # [4]
```

## Implementation

```python
def calculate_entropy(messages: Sequence[Sequence[int]]) -> float:
    # [step 1]
    cnt = Counter()
    # [step 2]
    # {k: 1 ...} counts each symbol once per message
    for m in messages:
        cnt.update({k: 1 for k in m})
    # [step 3]
    tot = cnt.total()
    # [step 4]
    return -sum(c / tot * math.log(c / tot) for c in cnt.values())
```
