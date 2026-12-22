# main

Function, the entry point of the command `byron`, defined in `src/byron/cli.py`.

## Overview

Runs the Typer app; `[project.scripts]` in `pyproject.toml` installs it as `byron`. Importing `byron.cli` without Typer (the extra `cli`) leaves at once with a message that says to install it, rather than a traceback.

## Pseudocode

```text
app()   # (1)
```

## Steps

1. Run the command line.
