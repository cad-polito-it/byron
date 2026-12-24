# fitness

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The command `byron fitness`: shows the statistics of the fitness values saved in a checkpoint ([`EvaluatorABC.fitness_stats`](../classes/evaluator/EvaluatorABC.md)).

## Implementation

```python
@app.command('fitness')
def fitness(checkpoint: _CHECKPOINT = None) -> None:
    _saved_evaluator(checkpoint).fitness_stats(byron_logging._console)
```
