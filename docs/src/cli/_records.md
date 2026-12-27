# _records

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the individuals in the data of a file, each one once, as [`_Record`](_Record.md) objects, so that checkpoints and problems are listed and exported by the same code. The best ones come first; those without a valid fitness are the last, in the order of the file. The position in the list, from 1, is the number `n` that the user sees. In a file of problems they are the individuals of the problems, and the slowest ones, with a problem of kind `slow`.

## Pseudocode

```text
saved ← the individuals of the population, or those of the problems and the slowest ones
for each (individual, problem) ∈ saved:
    add the individual to the records if its id is new; add the problem to its record
return the records sorted by fitness (_compare)
```

## Implementation

```python
def _records(data: dict) -> list[_Record]:
    # NOTE[GX]: the same list for checkpoints and problems (27-dec-2026)
    if data['format'] == POPULATION_FORMAT:
        saved = [(i, None) for i in data['individuals']]
    else:
        saved = [
            (i, {k: v for k, v in e.items() if k != 'individuals'}) for e in data['problems'] for i in e['individuals']
        ]
        for slow in data['slowest']:
            reason = _format_seconds(slow['seconds']) + (", an outlier" if slow['outlier'] else '')
            saved.append((slow['individual'], {'kind': 'slow', 'reason': reason, 'seconds': slow['seconds']}))
    records: dict[int, _Record] = dict()
    for individual, problem in saved:
        fitness = fitness_from_json(individual.get('fitness'))
        record = records.setdefault(individual['id'], _Record(individual=individual, fitness=fitness))
        if problem is not None:
            record.problems.append(problem)
    return sorted(records.values(), key=cmp_to_key(lambda a, b: _compare(a.fitness, b.fitness)))
```
