# _operators_table

Function, defined in `src/byron/sys.py`.

## Overview

Builds the `rich` table of the genetic operators with their statistics, which `operators_stats` prints (until 20-Dec-2026 it was `operators_table`, which printed the table and also returned it, so a notebook showed it twice). The table has one section per kind of operator (initializers, mutations, crossovers, in this order), each headed by a bold label row and sorted by name. Operators with another number of parents get a generic `<n>-parent operators` section instead of raising `KeyError`. Calls and offspring are counts, with thousands separators. Aborts are a percentage of the calls, successes and failures a percentage of the offspring, with one decimal. All is black, except the problems (red) and the warnings (dark yellow): aborts and failures are red above 99% and yellow above 90%, successes red below 1% and yellow below 10% (the yellow of aborts and failures started at 10% from 22-Dec-2026 and was back at 90% the same day). A percentage of nothing is a dash. Initializers have no parents to beat, so they never count a success or a failure, and those two cells are blank. The rows of the operators never called, or that always aborted (every call aborted), are grayed out: dimmed and in italics (since 22-Dec-2026), and without the colors, since gray is all there is to say.

## Pseudocode

```text
ops ← sorted(get_operators(), key = (num_parents or −1, name))      # (1)
label ← {None: 'Initializers', 1: 'Mutations', 2: 'Crossovers'}     # (2)
percent(part, whole, red, yellow, gray):                            # (3)
    if whole = 0: return '–'
    f ← part / whole
    color ← none if gray, else red if red(f), else yellow if yellow(f), else none
    return f as 'x.x%', in that color
T ← table with columns Operator (as wide as the longest name), Calls, Aborts, Offspring, Successes, Failures   # (4)
for each run G of ops with the same num_parents:                    # (5)
    add row (label[num_parents] or '<n>-parent operators')
    for op in G:                                                    # (6)
        s ← op.stats
        always_aborts ← s.calls > 0 and s.aborts = s.calls
        add row (name, s.calls, percent(s.aborts, s.calls, > 99%, > 90%, always_aborts), s.offspring,
                 percent(s.successes, s.offspring, < 1%, < 10%) or '' if initializer,
                 percent(s.failures, s.offspring, > 99%, > 90%) or '' if initializer)
        dim and italicize the row if s.calls = 0 or always_aborts                 # (7)
    close the section
return T                                                            # (8)
```

## Steps

1. Sort the operators, treating initializers as having −1 parents, so that each kind is one consecutive run.
2. Map the number of parents to the label of its section.
3. Format a rate as a percentage with one decimal and color it, unless the row is grayed out: the rate is red when it is a problem, dark yellow when it is a warning, black otherwise.
4. Create the table, titled "Genetic Operators". The operator column never wraps and is as wide as the longest name, and the percentage columns are at least 6 characters wide (`100.0%`), so narrow terminals shorten the headers instead.
5. For each kind, add a bold label row, then its operators, then a section line.
6. Each operator row holds the name, the counts and the percentages of its `Statistics`.
7. Dim the row of an operator never called or that always aborted (added on 22-Dec-2026).
8. Return the table.
