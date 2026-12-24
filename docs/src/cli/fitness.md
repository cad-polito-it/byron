# fitness

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | not committed, plus uncommitted changes |
| Page written | 2026-12-24 |

## Overview

The command `byron fitness`: shows the statistics of the fitness values saved in a checkpoint ([`EvaluatorABC.fitness_stats`](../classes/evaluator/EvaluatorABC.md)).

## Implementation

```python
@app.command('fitness')
def fitness(checkpoint: _CHECKPOINT = None) -> None:
    _saved_evaluator(checkpoint).fitness_stats(byron_logging._console)
```
