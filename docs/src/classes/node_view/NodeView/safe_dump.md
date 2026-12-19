> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.safe_dump

Property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

Renders the macro of the node as text without ever raising: placeholders that cannot be resolved are left as `{name}`, and other errors are returned as their message. For frames it returns the name of the class. The plotting helpers use it to label macros. It reads the live global defaults, not the ones of a population (W2).

## Pseudocode

```text
if the node is a MACRO:                                                    # (1)
    P ← DEFAULT_EXTRA_PARAMETERS | attributes of the node                  # (1)
    P._node ← NodeView(self.ref)                                           # (1)
    dumped ← None
    while dumped is None:                                                  # (2)
        try: dumped ← selement.dump(ValueBag(P))                           # (2)
        on KeyError k:                                                     # (3)
            if k ∈ P: return '?'                                           # (3)
            P[k] ← '{' + k + '}'                                           # (3)
        on any other exception e: return str(e)                            # (4)
else: dumped ← str(class of the selement)                                  # (5)
return dumped                                                              # (6)
```

## Steps

1. For a macro node, merge the default extra parameters with the attributes of the node (its parameters), and add `_node`.
2. Try to render the macro with `Macro.dump`.
3. If a placeholder is missing, add it with its own placeholder text as value, and retry; if the missing key is already present, give up and return `?` to avoid looping.
4. On any other error, return its message.
5. For a frame, return the `str()` of its class, i.e., its `BYRON_CLASS_NAME`.
6. Return the text.
