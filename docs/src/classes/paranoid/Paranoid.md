# Paranoid

Class.

| | |
| --- | --- |
| Source | `classes/paranoid.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

An abstract class of the objects that implement `run_paranoia_checks()`. The method checks the internal consistency of the object: subclasses override it to implement their specific checks, and throw an exception whenever an inconsistency is detected; it always returns `True`, so that it is used as `assert foo.run_paranoia_checks()`. The checks may be computationally intensive and are not meant for production (`-O`).

## run\_paranoia\_checks

Checks the internal consistency of a paranoid object; the base implementation always returns `True`.

```python
def run_paranoia_checks(self) -> bool:
    return True
```
