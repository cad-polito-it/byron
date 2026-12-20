# default

Function, the callback of the Typer app, defined in `src/byron/cli.py`.

## Overview

Runs before every command; when the command line names none (`byron` alone), it lists the checkpoints in the current directory, as `byron list .`.

## Pseudocode

```text
if no command was given: list_checkpoints('.', recursive=False)   # (1)
```

## Steps

1. Without a command, list the checkpoints of the current directory.
