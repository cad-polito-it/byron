# _numbered

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Returns the file name of the checkpoint of a generation, replacing `{generation}` in the template with the number. A template without `{generation}` is returned unchanged. It uses a plain replacement rather than `str.format`, so other braces in a path are left alone.

## Pseudocode

```text
return Path(template with '{generation}' replaced by str(generation))      # (1)
```

## Steps

1. Replace every `{generation}` in the template with the generation, and return the result as a `Path`.
