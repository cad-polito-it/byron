# FitnessABC.__str__

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

A fitness prints as its decorated value followed by `Ƒ`, e.g. `42Ƒ`, `ℝ0.5Ƒ` for a `Float`, or `ᴙ3Ƒ` for a reversed one.

## Pseudocode

```text
return self._decorate() + 'Ƒ'  # (1)
```

## Steps

1. Append `Ƒ` to the decorated value.
