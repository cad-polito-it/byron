> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# calculate_delta_entropy

Function, defined in `src/byron/tools/entropy.py`.

## Overview

A debugging helper: for each message, it computes how much the entropy of the whole set of messages would drop if that message were removed, and prints the values. Despite the annotation, it returns `None` (known bug L12). Nothing in Byron calls it.

## Pseudocode

```text
messages ← [Counter(m) for m in messages]                         # (1)
big ← Counter();  for m in messages: big += {k: 1 for k in m}     # (2)
tot ← total(big)                                                  # (2)
H ← −Σ_{c ∈ big} (c / tot) · ln(c / tot)                          # (3)
for m in messages:                                                # (4)
    big −= m                                                      # (4)
    H' ← −Σ_{c ∈ big} (c / tot) · ln(c / tot)                     # (4)
    print H, '->', H', 'D=', H − H'                               # (4)
    big += m                                                      # (4)
```

## Steps

1. Turn each message into a counter of its symbols.
2. Count, for each symbol, the number of messages containing it, and the total.
3. Compute the entropy of the whole set.
4. For each message, subtract its counter (with repetitions, unlike step 2, and dropping symbols whose count falls to zero or below), compute the entropy of the rest with the original total as denominator, print the old value, the new one and their difference, and add the message back. The add-back is with repetitions, so a message with repeated symbols leaves the counter changed for the following messages.
