# ParameterStructuralABC.__format__

Method of `ParameterStructuralABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Formats a reference as its target node, honoring the format specification, or as `*UNSET*` if it has no target. In a macro text, `{target}` thus renders as `n42`, which matches the default label of the target node.

## Pseudocode

```text
t ← self.value                                                   # (1)
return format(self.value, format_spec) if t is not None else '*UNSET*'  # (2)
```

## Steps

1. Read the target.
2. If there is one, read it again and format it; otherwise return `*UNSET*`. With an empty specification, the `Node` is rendered by its `repr`, `n` followed by the id.
