# calculate_delta_entropy

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/entropy.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/entropy.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

A debugging aid: for each message, prints the entropy of the messages with and without it, and the difference. It returns nothing, and the entropies of the reduced set are computed with the total number of symbols of the full set, as the denominator. Nothing in `src/byron` calls it.

## Pseudocode

```text
big ← symbols of all the messages, once per message                          # [1]
total_entropy ← entropy of big                                               # [2]
for m ∈ messages: big ← big − m; entropy ← entropy of big; print; big ← big + m   # [3]
```

## Known bugs

- **L12** (Low): it prints its results and returns `None`.
- **L39** (Low): `big` counts a symbol once per message, but each `m` is removed and added back with all its repetitions, so a message with repeated symbols gives a wrong entropy, and changes `big` for the messages that follow.

## Implementation

```python
def calculate_delta_entropy(messages: Sequence[Sequence[int]]) -> float:
    # [step 1]
    messages = [Counter(m) for m in messages]
    big_message = Counter()
    for m in messages:
        big_message.update({k: 1 for k in m})
    total_symbols = big_message.total()

    # [step 2]
    total_entropy = -sum(c / total_symbols * math.log(c / total_symbols) for c in big_message.values())
    # [step 3]
    # Counter subtraction drops the non-positive counts
    for m in messages:
        big_message -= m
        entropy = -sum(c / total_symbols * math.log(c / total_symbols) for c in big_message.values())
        print(total_entropy, '->', entropy, 'D=', total_entropy - entropy)
        big_message += m
```
