# show

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints (plus uncommitted changes)* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The command `byron show`: shows a checkpoint (file, generation, size, version of Byron that saved it) and a table of its best individuals (`--top`, 10 by default, 0 for all): rank, id, fitness, birth, age, operator and number of lines of the phenotype.

## Pseudocode

```text
path, data ← _load(checkpoint)                                                     # [1]
print the summary line                                                             # [2]
table ← columns Rank, Id, Fitness, Birth, Age, Operator, Lines                      # [3]
ranked ← _ranked(individuals)                                                      # [4]
for rank, (individual, fitness) ∈ the first `top` (all if 0): add a row            # [5]
print the table                                                                    # [6]
```

## Implementation

```python
@app.command('show')
def show(checkpoint: _CHECKPOINT = None, top: ... = 10) -> None:
    # [step 1]
    path, data = _load(checkpoint)
    console = byron_logging._console
    # [step 2]
    console.print(
        f"[bold]{path}[/]: generation {data['generation']}, {len(data['individuals'])} individuals,"
        + f" saved by Byron {data.get('byron_version', '?')}"
    )
    # [step 3]
    table = Table()
    for column in ('Rank', 'Id', 'Fitness', 'Birth', 'Age', 'Operator', 'Lines'):
        table.add_column(column, justify='left' if column in ('Fitness', 'Operator') else 'right')
    # [step 4]
    ranked = _ranked(data['individuals'])
    # [step 5]
    for rank, (individual, fitness) in enumerate(ranked[:top] if top > 0 else ranked, start=1):
        age = individual.get('age', dict())
        phenotype = individual.get('phenotype')
        table.add_row(
            str(rank),
            str(individual['id']),
            str(fitness),
            str(age.get('birth', '')),
            str(age.get('apparent_age', '')),
            str(individual.get('lineage', dict()).get('operator') or ''),
            '' if phenotype is None else str(len(phenotype.splitlines())),
        )
    # [step 6]
    console.print(table)
```
