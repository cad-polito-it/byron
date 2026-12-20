# _fail

Function, defined in `src/byron/cli.py`.

## Overview

Logs an error through `byron.logging` and leaves the command with exit status 1 (`typer.Exit`). Every failure of the command line goes through it, so the message follows the usual form (problem, `: expected …`, `— hint`).

## Pseudocode

```text
log error message           # (1)
raise typer.Exit(code=1)    # (2)
```

## Steps

1. Log the message at level ERROR.
2. Leave the command with exit status 1.
