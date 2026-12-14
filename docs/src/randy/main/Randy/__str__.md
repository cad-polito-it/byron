# Randy.__str__

Method of `Randy`, defined in `/src/byron/randy/main.py`.

## Overview

Describes the generator with its address and its full state, which is long (the Mersenne Twister state has 625 numbers).

## Pseudocode

```text
return 'Randy @ ' + hex(id(self)) + ' (state=' + str(self.state) + ')'  # (1)
```

## Steps

1. Return the address and the state.
