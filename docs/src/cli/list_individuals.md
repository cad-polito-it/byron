# list_individuals

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

The action `--list` of both commands: lists the individuals of a file ([`_records`](_records.md)) in a table with the number in the list, the id, the fitness, the birth, the operator, the lines of the phenotype, and the problems (the kind, and the first line of the reason). The line above the table has the version of Byron and the totals of the problems ([`_totals`](_totals.md)). What is not known is `n.a.`, as the problems in a checkpoint.

## Implementation

```python
def list_individuals(file: Path | None = None, format_: str = POPULATION_FORMAT) -> None:
    path, data = _load(file, format_)
    console = byron_logging._console
    summary = [f"saved by Byron {data.get('byron_version', '?')}", *_totals(data)]
    console.print(f"[bold]{escape(str(path))}[/]: {escape(', '.join(summary))}", highlight=False)
    table = Table()
    for column in ('n', 'id', 'Fitness', 'Birth', 'Operator', 'Lines', 'Problem'):
        is_text = column in ('Fitness', 'Operator', 'Problem')
        # in a narrow terminal, only the long columns shrink
        is_long = column in ('Operator', 'Problem')
        table.add_column(column, justify='left' if is_text else 'right', no_wrap=not is_long, overflow='ellipsis')
    for n, record in enumerate(_records(data), start=1):
        phenotype = record.individual.get('phenotype')
        # the first line only, a reason may be long
        problems = [f"{p['kind']}: {(p['reason'].splitlines() or [''])[0]}" for p in record.problems]
        table.add_row(
            str(n),
            str(record.individual['id']),
            'n.a.' if record.fitness is None else escape(str(record.fitness)),
            str(record.individual.get('age', dict()).get('birth', 'n.a.')),
            _operator_name(record.individual) or 'n.a.',
            'n.a.' if phenotype is None else str(len(phenotype.splitlines())),
            escape('\n'.join(problems)) or 'n.a.',
        )
    console.print(table)
```
