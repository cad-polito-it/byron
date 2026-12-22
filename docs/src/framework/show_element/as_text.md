# as_text

Function, defined in `src/byron/framework/show_element.py`, exported as `byron.f.as_text`.

## Overview

Shows what an element of a grammar produces, as text: for a frame or a macro, a random individual generated from it with a fixed seed; for a parameter class, eight random values of it; for an individual, its phenotype. Each node is followed by a debug comment with its path and type if `$dump_node_info` is set, globally (`set_global_option`) or in `extra_parameters`, unless `node_info` is given, which wins; the option is off by default (before 20-Dec-2026, `node_info` defaulted to true and always overrode it). In a notebook it prints the text and returns `None`; elsewhere it returns the text. The notebook detection is fragile (M18).

## Pseudocode

```text
if element is a parameter class:                                          # (1)
    F ← macro(name of element + '\n• {p1}\n … • {p8}\n', p1 … p8 = element)  # (1)
    node_info ← False;  I ← _generate_random_individual(F, seed)          # (1)
else if element is an SElement class: I ← _generate_random_individual(element, seed)  # (2)
else if element is an Individual: I ← element                             # (3)
else: raise NotImplementedError                                           # (3)
P ← DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | (extra_parameters or {})  # (4)
if node_info ≠ None: P.$dump_node_info ← node_info                       # (4)
I ← I.canonic_representation                                              # (5)
G.nodes[NODE_ZERO].$omit_from_dump ← True                                 # (5)
text ← I.dump(P)                                                          # (5)
delete G.nodes[NODE_ZERO].$omit_from_dump                                 # (5)
if notebook_mode: print text;  return None                                # (6)
return text                                                               # (6)
```

## Steps

1. For a parameter class, build a macro that prints the name of the class and eight independent instances of the parameter, and generate it; node information is turned off. The name is written in the text, with its braces doubled, rather than through `{p1.__class__}`: in a dump, a frame parameter is the text of its tree, a `str`.
2. For a frame or macro class, generate a random individual from it, with seed 42 by default, without changing the state of `rrandom`.
3. Use an individual as it is; reject anything else with `NotImplementedError`.
4. Merge the current global defaults and options with `extra_parameters`, and, if `node_info` is given, set `$dump_node_info` to it; otherwise the merged value of the option is used.
5. Take the canonical representation of the individual, a copy whose nodes are renumbered from `n0` in the order of the phenotype, as `as_forest` and the evaluators do: the numbers are the same at every call, whereas the raw ids come from a global counter and grew (before 20-Dec-2026 they were dumped as they were; the individual of the caller is not changed). Mark `NODE_ZERO` so that its header is not printed, dump the individual, and remove the mark. Since node attributes override the defaults in `dump`, the mark applies only to `NODE_ZERO`.
6. In a notebook, print the text and return `None`; otherwise return it.
