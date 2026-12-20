# version

Function, the command `byron version`, defined in `src/byron/cli.py`.

## Overview

Prints the version, codename and date of Byron, and its copyright, as `python -m byron` does.

## Pseudocode

```text
v, d ← __version__ split at its last '.'       # (1)
{% raw %}print "Byron v{v} \"{codename}\" ({d} @ {date})"   # (2){% endraw %}
print __copyright__                             # (2)
```

## Steps

1. Split the development tag from the version.
2. Print the version line and the copyright.
