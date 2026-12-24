# Paranoid

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/paranoid.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/paranoid.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

An abstract class of the objects that implement `run_paranoia_checks()`. The method checks the internal consistency of the object: subclasses override it to implement their specific checks, and throw an exception whenever an inconsistency is detected; it always returns `True`, so that it is used as `assert foo.run_paranoia_checks()`. The checks may be computationally intensive and are not meant for production (`-O`).

## run\_paranoia\_checks

Checks the internal consistency of a paranoid object; the base implementation always returns `True`.

```python
def run_paranoia_checks(self) -> bool:
    return True
```
