# _is_compressed

Private function, defined in `/src/byron/classes/jsonable.py`.

## Overview

Tells whether a file is compressed with gzip, from its name: whether it ends with `.gz`.

## Pseudocode

```text
return filepath.name ends with '.gz'  # (1)
```

## Steps

1. Check the suffix of the file name only; the content is not inspected.
