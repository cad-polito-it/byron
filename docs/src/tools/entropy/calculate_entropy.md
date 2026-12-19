> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# calculate_entropy

Function, defined in `src/byron/tools/entropy.py`.

## Overview

Computes the Shannon entropy, in nats, of the symbols of a set of messages, counting each symbol at most once per message. `Population.entropy` applies it to the `as_message` of the individuals. Since the symbols include node ids, which are unique across individuals, the value does not measure diversity (known bug M3).

## Pseudocode

```text
cnt ← Counter()                                         # (1)
for m in messages: cnt += {k: 1 for k in m}             # (1)
tot ← total(cnt)                                        # (2)
return −Σ_{c ∈ cnt} (c / tot) · ln(c / tot)             # (3)
```

## Steps

1. Count, for each symbol, the number of messages that contain it; repetitions within a message are counted once.
2. Sum the counts.
3. Return the entropy of the resulting distribution, with the natural logarithm. With no messages the total is 0 and the sum is empty, so the result is `-0.0`.
