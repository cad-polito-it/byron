# Byron.__str__

Method of `Byron`, defined in `/src/byron/classes/byron.py`.

## Overview

Returns a one-line banner with the version and the code name of Byron, e.g. `This is Byron v0.8a1 "Don Juan"`.

## Pseudocode

```text
return 'This is Byron v' + __version__ + ' "' + __codename__ + '"'  # (1)
```

## Steps

1. Format and return the banner from the global symbols `__version__` and `__codename__`.
