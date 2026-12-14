# Vector.__init__

Method of `Vector`, defined in `/src/byron/fitness/basic.py`.

## Overview

Creates a fitness made of several fitness values, compared lexicographically: the first element decides, then the second, and so on. The elements must already be fitness objects; `Lexicographic` converts plain numbers.

## Pseudocode

```text
self._values ← tuple(values)  # (1)
```

## Steps

1. Store the elements as a tuple; they are not checked.
