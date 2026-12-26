# calculate_entropy

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/entropy.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/entropy.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Returns the Shannon entropy, in bits, of a set of messages put together. Each message is a `Counter` of symbols, and the occurrences add up. With no symbols, the entropy is 0. [`Population.entropy`](../../classes/population/Population.md#entropy) uses it on the symbols of the individuals, for the 𝐻 shown in the logs.

With *N* occurrences in all, −Σ (c / N) · log₂(c / N) is log₂ N − (Σ c · log₂ c) / N: the second form needs only two sums, which [`calculate_delta_entropies`](calculate_delta_entropies.md) updates cheaply.

## Pseudocode

```text
whole ← sum of the messages                             # [1]
N ← Σ c;  W ← Σ c · log₂ c   for c ∈ whole              # [2]
return log₂ N − W / N, or 0 if N = 0                    # [2]
```

## Implementation

```python
def calculate_entropy(messages: Iterable[Counter[int]]) -> float:
    # [step 1]
    whole = _merge(messages)
    # [step 2]
    return _entropy(whole.total(), math.fsum(_weight(c) for c in whole.values()))


def _merge(messages: Iterable[Counter[int]]) -> Counter[int]:
    whole = Counter()
    for m in messages:
        whole.update(m)
    return whole


def _weight(count: int) -> float:
    return count * math.log2(count) if count else 0.0


def _entropy(total: int, weights: float) -> float:
    # never negative, not even because of the rounding
    return max(0.0, math.log2(total) - weights / total) if total else 0.0
```
