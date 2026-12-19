> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# GrammarSignature.from_description

Static method of `GrammarSignature`, defined in `src/byron/framework/signature.py`.

## Overview

Rebuilds a signature from a description saved in a checkpoint, recomputing its digest. The element classes are not available, so `elements` is empty. Two signatures are equal when their digests are equal.

## Pseudocode

```text
return GrammarSignature(_digest(description), description)  # (1)
```

## Steps

1. Compute the digest of the description and build the signature, without elements.
