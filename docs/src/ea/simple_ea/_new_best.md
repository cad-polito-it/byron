# _new_best

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Logs, at level INFO, the best individual of a population, as described by [`_individual_summary`](_individual_summary.md). It does nothing, and builds no description, if INFO is disabled. Called by [`simple_ea`](simple_ea.md) after the initialization and whenever the best improves.

## Implementation

```python
def _new_best(population: Population) -> None:
    # describing an individual is costly
    if not byron_logging.is_enabled_for(byron_logging.INFO):
        return
    byron_logging.info("SimpleEA: 🍀 %s", _individual_summary(population))
```
