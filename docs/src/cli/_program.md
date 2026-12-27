# _program

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the phenotype of a saved individual with the nodes named `n1`, `n2`… in the order of the phenotype. A checkpoint holds the ids of the genome, which are renamed ([`_canonic_ids`](_canonic_ids.md), [`_renamed`](_renamed.md)); a problem is saved as it was evaluated, i.e., already in this form, which is also that of the names in the messages of the external tools. Used by [`export`](export.md).

## Implementation

```python
def _program(data: dict, individual: dict) -> str:
    phenotype = individual['phenotype']
    if data['format'] == POPULATION_FORMAT:
        return _renamed(phenotype, _canonic_ids(individual))
    # a problem is saved as it was evaluated, i.e., already in this form,
    # which is that of the names in the messages
    return phenotype
```
