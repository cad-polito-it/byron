> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# operators_table

Function, defined in `src/byron/sys.py`.

## Overview

Prints the built-in genetic operators with their statistics as a `rich` table, and returns the table: the alternative to `log_operators`, which logs one line per operator. The table has one section per kind of operator (initializers, mutations, crossovers, in this order), each headed by a bold blue label row and sorted by name. Operators with 0 or more than 2 parents get a generic `<n>-parent operators` section instead of raising `KeyError`. Calls and offspring are counts, with thousands separators. Aborts are a percentage of the calls, successes and failures a percentage of the offspring, with one decimal, each colored on a hue scale from red through yellow to green: red is 100% aborts or failures, or no successes; green is no aborts or failures, or 50% successes and more. A percentage of zero calls or zero offspring is a dash. Initializers have no parents to beat, so they never count a success or a failure, and those two cells are blank. Rows of operators never called are dimmed, and the note, in a centered column, is 😱 when every call aborted. The table has no outer border, so that it fits in 80 columns. It goes to the given console, or to a new one on standard output.

## Pseudocode

```text
ops ← sorted(get_operators(), key = (num_parents or −1, name))      # (1)
label ← {None: 'Initializers', 1: 'Mutations', 2: 'Crossovers'}     # (2)
percent(part, whole, best):                                         # (3)
    if whole = 0: return '–'
    f ← part / whole
    score ← min(f / best, 1) if best > 0 else 1 − f
    return f as 'x.x%', colored with hue 120° · score (0° red, 120° green)
T ← table without outer border, columns Operator (as wide as the longest name), Calls, Aborts, Offspring, Successes, Failures, Note  # (4)
for each run G of ops with the same num_parents:                    # (5)
    add row (label[num_parents] or '<n>-parent operators')
    for op in G:                                                    # (6)
        s ← op.stats
        add row (name, s.calls, percent(s.aborts, s.calls, 0), s.offspring,
                 percent(s.successes, s.offspring, 0.5) or '' if initializer,
                 percent(s.failures, s.offspring, 0) or '' if initializer,
                 '😱' if s.calls > 0 and s.calls = s.aborts)
        dim the row if s.calls = 0
    close the section
print T on console (new Console if none)                            # (7)
return T
```

## Steps

1. Sort the operators, treating initializers as having −1 parents, so that each kind is one consecutive run.
2. Map the number of parents to the label of its section.
3. Format a rate as a percentage with one decimal and color it: `best` is the rate shown full green (50% for successes); with `best` 0 (aborts, failures) the scale is reversed, and 0% is green. The hue goes from red through yellow to green, at 85% brightness so that yellow stays readable on light backgrounds.
4. Create the table, titled "Genetic Operators". The operator column never wraps and is as wide as the longest name, and the percentage columns are at least 6 characters wide (`100.0%`), so narrow terminals shorten the headers instead; without the outer border, the table fits in 80 columns.
5. For each kind, add a bold blue label row, then its operators, then a section line.
6. Each operator row holds the name, the counts and the colored percentages of its `Statistics`, and the note.
7. Print the table on the console and return it.
