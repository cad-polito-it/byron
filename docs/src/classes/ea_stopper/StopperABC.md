# StopperABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/ea_stopper.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/ea_stopper.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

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
