> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.fasten

Method of `ParameterStructuralABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Binds the parameter to the node that holds it, and gives it a fresh key. If the node already has a `LINK` edge with the old key, e.g., after cloning or relabeling, the edge is re-created with the new key, so the reference keeps its target and no two parameters share a key. Everything that creates, copies or relabels nodes calls it, through `fasten_subtree_parameters`.

## Pseudocode

```text
assert node_reference is a NodeReference to an existing node of a MultiDiGraph  # (1)
self._node_reference ← node_reference                                         # (2)
old ← self.value                                                              # (3)
if old: self.value ← None                                                     # (3)
self._key ← generate_new_key()                                                # (4)
if old: self.value ← old                                                      # (5)
```

## Steps

1. In paranoia mode, check that the argument is a `NodeReference`, that its graph is a `MultiDiGraph`, that its node is an `int`, and that the node is in the graph.
2. Store the reference.
3. Read the current target, i.e., the target of the edge leaving the new node with the current key; if there is one, remove that edge.
4. Draw a new key.
5. If there was a target, add the `LINK` edge again with the new key. The test is on truthiness, so a reference to `NODE_ZERO` (node 0) would be lost.
