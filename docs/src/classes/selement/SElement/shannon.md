# SElement.shannon

Abstract property of `SElement`, defined in `/src/byron/classes/selement.py`.

## Overview

The list of integer symbols that the element contributes to the "message" of an individual, used to compute entropy. The base implementation raises `NotImplementedError`; frames and macros return the hash of their class.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`; subclasses override it.
