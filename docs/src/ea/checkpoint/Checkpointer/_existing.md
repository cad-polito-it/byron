# Checkpointer._existing

Method of `Checkpointer`, defined in `src/byron/ea/checkpoint.py`.

## Overview

Lists the checkpoints of this run on disk, as `(generation, mtime, name)` tuples, in no particular order. For a name without symbols, the file if it exists; for a name with symbols, every existing file it matches. Used by `latest`, which picks the largest, and by `start`, which deletes them all when a new run begins.

## Pseudocode

```text
if template is None: return []                                                   # (1)
if _fields(template) = ∅:                                                        # (2)
    p ← Path(template.format())                                                  # (2)
    return [(−1, mtime(p), p)] if p exists else []                               # (2)
pattern, regex ← _patterns(template)                                             # (3)
found ← []                                                                       # (4)
for name in glob(pattern) if regex.fullmatch(name):                              # (4)
    g ← the digits of the generation group, as an int, or −1 without it          # (4)
    found += (g, mtime(name), name)                                              # (4)
return found                                                                     # (5)
```

## Steps

1. Without checkpoints, return an empty list.
2. With a fixed name, return its file, with generation −1, if it exists; `format()` turns {% raw %}`{{` and `}}`{% endraw %} into braces.
3. Build the glob pattern and the regular expression of the template.
4. List the files that match both, with their generation (−1 if the name has none) and modification time.
5. Return them.
