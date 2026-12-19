> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# GrammarSignature.summarize_diff

Method of `GrammarSignature`, defined in `src/byron/framework/signature.py`.

## Overview

Describes the differences from another grammar in at most 10 indented lines, plus one that counts the others, for a warning. `Population.from_json` uses it when a checkpoint was saved with a different grammar.

## Pseudocode

```text
lines ← self.diff(other)                                                 # (1)
if len(lines) > 10: lines ← lines[:10] + ['… and n more differences']    # (2)
return join('  ' + l for l in lines, '\n')                               # (3)
```

## Steps

1. Compute the differences.
2. Keep the first 10 and add a line with the number of the others.
3. Indent each line by two spaces and join them with newlines.
