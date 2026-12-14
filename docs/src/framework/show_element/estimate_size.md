# estimate_size

Function, defined in `/src/byron/framework/show_element.py`, exported as `byron.f.estimate_size`.

## Overview

Meant to print the approximate memory size of an individual generated from an element, or of a given individual, with binary prefixes (KiB, MiB, …). It never works: for an individual it assigns to a misspelled variable and raises `UnboundLocalError`, and for an element it reads `Individual.size`, which raises `AttributeError` (known bug L7).

## Pseudocode

```text
if element is an Individual: individuals ← element                    # (1) misspelled
else: individual ← _generate_random_individual(element, seed)         # (1)
size ← individual.size                                                # (2) fails
i ← 0;  while size > 1024: i += 1;  size /= 1024                      # (3)
print '≈' + round(size) + prefix[i] + 'B'                             # (3)
```

## Steps

1. Take the individual (stored in `individuals`, so `individual` stays unbound) or generate one with seed 42 by default.
2. Read its size; both paths fail here.
3. The intended logic: divide by 1,024 until the value is at most 1,024, and print it rounded with the corresponding binary prefix. Nothing is returned.
