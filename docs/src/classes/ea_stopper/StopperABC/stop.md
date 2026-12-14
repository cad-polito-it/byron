# StopperABC.stop

Abstract method of `StopperABC`, defined in `/src/byron/classes/ea_stopper.py`.

## Overview

Decides whether the evolution should stop, given the current population; subclasses must override it. The base implementation raises `NotImplementedError`.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`. A concrete stopper returns `True` to stop the run, `False` to continue.
