> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _digest

Private function, defined in `src/byron/framework/signature.py`.

## Overview

Returns the SHA-256, in hexadecimal, of the canonical JSON form of a description: keys sorted, no spaces, non-ASCII characters kept, UTF-8 encoded.

## Pseudocode

```text
s ← json.dumps(description, sort_keys, ensure_ascii = False, separators = (',', ':'))  # (1)
return sha256(utf8(s)).hexdigest()                                                     # (2)
```

## Steps

1. Serialize the description canonically.
2. Return the hexadecimal SHA-256 of its UTF-8 encoding.
