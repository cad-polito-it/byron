# Paranoid

Class.

| | |
| --- | --- |
| Source | `classes/paranoid.py` |
| Code last changed | `8ff5664`, 2026-12-13, version 0.8a1.dev67 (docs: fix typos and adopt the NumPy style in docstrings) |
| Page written | 2026-12-24 |

## Overview

An abstract class of the objects that implement `run_paranoia_checks()`. The method checks the internal consistency of the object: subclasses override it to implement their specific checks, and throw an exception whenever an inconsistency is detected; it always returns `True`, so that it is used as `assert foo.run_paranoia_checks()`. The checks may be computationally intensive and are not meant for production (`-O`).

## run\_paranoia\_checks

Checks the internal consistency of a paranoid object; the base implementation always returns `True`.

```python
def run_paranoia_checks(self) -> bool:
    return True
```
