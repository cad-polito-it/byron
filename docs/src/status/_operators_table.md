# _operators_table

| 🖌️ |  |
| --- | --- |
| **Source** | [`status.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/status.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Builds the table of the genetic operators and their statistics shown by [`operators_stats`](operators_stats.md): one section per kind of operator (initializers, mutations, crossovers), each headed by its label and sorted by name, with the calls, aborts, offspring, successes and failures. Rows of operators never called, or that always aborted, are grayed out and in italics. Aborts are a percentage of the calls, successes and failures of the offspring. All is black, except warnings (dark yellow) and problems (red): aborts and failures are red above 99% and yellow above 90%, successes red below 1% and yellow below 10%. Initializers have no parents to beat, so their successes and failures are blank. A percentage of nothing is a dash.

## Pseudocode

```text
all_ops ← operators sorted by (num_parents, name)                              # [1]
table ← columns Operator, Calls, Aborts, Offspring, Successes, Failures        # [2]
for each group of equal num_parents: add a bold row with its label             # [3]
    for op in the group: add a row of counts and percentages                   # [4]
    gray and italic if it never called or always aborted                       # [4]
    add a section                                                              # [5]
return table                                                                   # [6]
```

## Known bugs

- **W7** (weird): the percentages of successes and failures use the offspring as the denominator, but both count calls, once per brood.

## Implementation

```python
def _operators_table() -> Table:
    # [step 1]
    all_ops = sorted(
        get_operators(),
        key=lambda o: (o.num_parents if o.num_parents is not None else -1, o.__name__),
    )
    descr = {None: "Initializers (0 parents)", 1: "Mutations (1 parent)", 2: "Crossovers (2+ parents)"}

    def percent(part: int, whole: int, red: Callable, yellow: Callable, gray: bool = False) -> str:
        # black unless a problem (red) or a warning (dark yellow); no color
        # on a grayed row, which is dimmed as a whole
        if not whole:
            return '–'
        fraction = part / whole
        color = '' if gray else 'red' if red(fraction) else '#b58900' if yellow(fraction) else ''
        text = f'{100 * fraction:.1f}%'
        return f'[{color}]{text}[/]' if color else text

    # [step 2]
    # names stay whole: the numeric columns shrink on narrow terminals instead
    table = Table(title="Genetic Operators", title_style='bold', box=box.SQUARE)
    width = max((len(o.__name__) for o in all_ops), default=0)
    table.add_column("Operator", no_wrap=True, min_width=width)
    for header in ("Calls", "Aborts", "Offspring", "Successes", "Failures"):
        # percentages are never cut: '100.0%' is 6 characters
        table.add_column(
            header, justify='right', min_width=6 if header in ("Aborts", "Successes", "Failures") else None
        )

    # [step 3]
    # all_ops is sorted by number of parents, so each kind is one run
    for num_parents, group in groupby(all_ops, key=lambda o: o.num_parents):
        # unknown arities get a generic label instead of a KeyError
        label = descr.get(num_parents, f"{num_parents}-parent operators")
        table.add_row(label, style='bold')
        for op in group:
            # [step 4]
            # NOTE[CC]: gray out, in italics, the operators that never gave
            # offspring, and warn from 90% of aborts or failures (22-dec-2026)
            s = op.stats
            initializer = op.num_parents is None
            always_aborts = s.calls > 0 and s.aborts == s.calls
            table.add_row(
                op.__name__,
                f'{s.calls:,}',
                percent(s.aborts, s.calls, lambda f: f > 0.99, lambda f: f > 0.9, always_aborts),
                f'{s.offspring:,}',
                '' if initializer else percent(s.successes, s.offspring, lambda f: f < 0.01, lambda f: f < 0.1),
                '' if initializer else percent(s.failures, s.offspring, lambda f: f > 0.99, lambda f: f > 0.9),
                style=None if s.calls and not always_aborts else 'dim italic',
            )
        # [step 5]
        table.add_section()

    # [step 6]
    return table
```
