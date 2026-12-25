# _text_labels

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:47:57 |

## Overview

Returns the labels of the macros in the figures: the first line of the text of each macro, stripped, followed by `…` if there are more lines. A macro without text has an empty label. The dollar signs are escaped, as matplotlib reads what is between two of them as math. Used by [`forest_figure`](forest_figure.md) and [`lgp_figure`](lgp_figure.md).

## Pseudocode

```text
for n ∈ macros:                                                  # [1]
    first ← first line of texts[n], or '' if n has no text       # [2]
    labels[n] ← strip(first), plus ' …' if more lines follow     # [3]
    escape the dollars in labels[n]                              # [3]
return labels                                                    # [4]
```

## Implementation

```python
def _text_labels(texts: dict[int, str], macros: Iterable[int]) -> dict[int, str]:
    labels = dict()
    # [step 1]
    for n in macros:
        # [step 2]
        first, more, _ = texts.get(n, '').partition('\n')
        # [step 3]
        # escaped, as matplotlib reads what is between two dollars as math
        labels[n] = (first.strip() + (' …' if more else '')).replace('$', r'\$')
    # [step 4]
    return labels
```
