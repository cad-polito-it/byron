# _format

Function, the callback of `--format`, defined in `src/byron/cli.py`.

## Overview

Returns the format of `export` named by a prefix of `src`, `forest` or `lgp`, case ignored, so that `-ff` is `--format forest` and `-fl` is `--format lgp`. Fails, as a bad parameter, if the prefix is empty, matches none or is ambiguous.

## Pseudocode

```text
matches ← [f in FORMATS that start with value.lower()] if value     # (1)
if len(matches) ≠ 1: raise typer.BadParameter                       # (2)
return matches[0]                                                   # (3)
```

## Steps

1. Find the formats that start with the value.
2. Refuse an empty, unknown or ambiguous value, listing the formats.
3. Return the only match.
