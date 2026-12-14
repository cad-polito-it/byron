# Checkpointer.latest

Property of `Checkpointer`, defined in `/src/byron/ea/checkpoint.py`.

## Overview

The latest checkpoint on disk for this run, or `None`. For a fixed name, the file if it exists; for a name with `{generation}`, the existing file with the highest generation number.

## Pseudocode

```text
if template is None: return None                                                 # (1)
if '{generation}' ∉ template: return Path(template) if it exists else None       # (2)
before, after ← template split at '{generation}'                                 # (3)
pattern ← name(before) + (\d+) + after, anchored at the end                      # (3)
found ← [(int(g), f) for f in parent(before).glob(name(before) + '*') if f.name matches]  # (4)
return the f with the largest g, or None                                         # (5)
```

## Steps

1. Without checkpoints, return `None`.
2. With a fixed name, return its path if the file exists.
3. Split the template around `{generation}` and build a regular expression matching the file names with a number in its place.
4. List the files of the folder that start with the fixed prefix and match the pattern, with their generation numbers.
5. Return the one with the highest generation, or `None` if there are none.
