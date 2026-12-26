# calculate_delta_entropies

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/entropy.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/entropy.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Returns, for each message, the variation of the entropy it causes: the entropy of all the messages ([`calculate_entropy`](calculate_entropy.md)) minus the entropy without that one, in bits. It is positive if the message adds diversity, and may be negative; it does not depend on the order of the messages. The variation of an only message is its entropy. [`Population.delta_entropies`](../../classes/population/Population.md#delta_entropies) uses it on the symbols of the individuals.

Without a message, only the terms of its own symbols change, so the others are not calculated again.

## Pseudocode

```text
whole ← sum of the messages                             # [1]
N ← Σ c;  W ← Σ c · log₂ c   for c ∈ whole              # [1]
H ← entropy(N, W)                                       # [2]
for m ∈ messages:                                       # [3]
    N′ ← N − occurrences in m                           # [3]
    W′ ← W with c − m[s] in place of c, for s ∈ m       # [3]
    append H − entropy(N′, W′)                          # [3]
```

## Implementation

The helpers `_merge`, `_weight` and `_entropy` are in the page of [`calculate_entropy`](calculate_entropy.md).

```python
def calculate_delta_entropies(messages: Sequence[Counter[int]]) -> list[float]:
    # [step 1]
    whole = _merge(messages)
    total, weights = whole.total(), math.fsum(_weight(c) for c in whole.values())
    # [step 2]
    entropy = _entropy(total, weights)
    # [step 3]
    # without a message, only the weights of its own symbols change
    return [
        entropy
        - _entropy(
            total - m.total(), weights + math.fsum(_weight(whole[s] - c) - _weight(whole[s]) for s, c in m.items())
        )
        for m in messages
    ]
```
