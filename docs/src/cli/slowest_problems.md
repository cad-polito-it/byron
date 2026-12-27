# slowest_problems

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

`byron problems --slowest`: shows the slowest individuals saved in a file, with the outliers in red, and how many outliers there were in the whole run. Fails if the log was not asked for them.

## Implementation

```python
def slowest_problems(file: Path | None = None) -> None:
    path, data = _load(file, PROBLEMS_FORMAT)
    if not data['slowest']:
        _fail(f"No slowest individuals in {path}: expected a file saved with the option 'slowest' of ProblemLog")
    threshold = data['outlier_threshold']
    console = byron_logging._console
    console.print(
        f"[bold]{path}[/]: {data['outliers']} outliers in {len(data['times'])} evaluations"
        + (f", above {_format_seconds(threshold)}" if threshold is not None else " (too few, or too similar, times)"),
        highlight=False,
    )
    table = Table()
    for column in ('Rank', 'id', 'Time', 'Outlier', 'Fitness', 'Operator'):
        table.add_column(column, justify='left' if column in ('Fitness', 'Operator') else 'right')
    for rank, slow in enumerate(data['slowest'], start=1):
        individual = slow['individual']
        table.add_row(
            str(rank),
            str(individual['id']),
            _format_seconds(slow['seconds']),
            'yes' if slow['outlier'] else '',
            str(fitness_from_json(individual.get('fitness'))),
            _operator_name(individual),
            style='red' if slow['outlier'] else None,
        )
    console.print(table)
```
