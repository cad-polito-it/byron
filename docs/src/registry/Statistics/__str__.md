> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Statistics.__str__

Method of `Statistics`, defined in `src/byron/registry.py`.

## Overview

Describes the statistics of an operator in one line, e.g. `20 calls; 3 aborts; 17 new individuals (👍5 👎2)`, with `(😱)` when every call aborted. The EAs and `check` print it.

## Pseudocode

```text
s ← nice(calls, 'call') + '; ' + nice(aborts, 'abort') + '; ' + nice(offspring, 'new individual')  # (1)
if calls = aborts: s += ' (😱)'                                                                    # (2)
if successes or failures: s += ' (👍' + successes + ' 👎' + failures + ')'                          # (3)
return s
```

## Steps

1. List the calls, the aborts and the offspring created.
2. Add a scream if all the calls aborted, including when there were no calls.
3. Add the successes and failures, when any was counted.
