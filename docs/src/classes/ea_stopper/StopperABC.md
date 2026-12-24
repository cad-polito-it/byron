# StopperABC

Class.

| | |
| --- | --- |
| Source | `classes/ea_stopper.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

The abstract base class of the stoppers: callables that tell an EA to stop, given the population. A subclass defines `stop`, and the instance is passed as the `stopper` of [`simple_ea`](../../ea/simple_ea/simple_ea.md), which calls it before each generation.

## \_\_call\_\_

Magic method: calls `stop` with the same arguments.

## stop

An abstract method: returns `True` if the run must stop; it raises `NotImplementedError`.

```python
@abc.abstractmethod
def stop(self, population: Population) -> bool:
    raise NotImplementedError
```
