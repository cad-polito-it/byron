> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# GrammarSignature.__str__

Method of `GrammarSignature`, defined in `src/byron/framework/signature.py`.

## Overview

Describes a signature by the first 12 hexadecimal digits of its digest, e.g. `Grammar signature 3fa1c2b4d5e6…`.

## Pseudocode

```text
return 'Grammar signature ' + digest[:12] + '…'  # (1)
```

## Steps

1. Return the truncated digest.
