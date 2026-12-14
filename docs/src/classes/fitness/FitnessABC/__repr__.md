# FitnessABC.__repr__

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

Represents a fitness by its module, its class and its address, without its value.

## Pseudocode

```text
return '<' + module + '.' + class name + ' @ ' + hex(id(self)) + '>'  # (1)
```

## Steps

1. Return the qualified class name and the hexadecimal address.
