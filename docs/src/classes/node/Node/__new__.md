> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Node.__new__

Method of `Node`, defined in `src/byron/classes/node.py`.

## Overview

Creates a node id. `Node` is an `int` subclass used to label the nodes of every genome: `Node()` returns the next value of a process-wide counter, so ids are unique across all individuals, while `Node(k)` wraps an explicit value (`NODE_ZERO` is `Node(0)`). Checkpoints save the counter, and loading one moves it past the saved value and the loaded ids (`Population.to_json`, `Population.from_json`).

## Pseudocode

```text
if node_id is not None: return int.__new__(Node, node_id)  # (1)
return int.__new__(Node, IDS.next('node'))                 # (2)
```

## Steps

1. With an explicit `node_id`, return a `Node` with that value, without touching the counter.
2. Otherwise, return a `Node` with the next node id of the process, from `IDS` (`src/byron/classes/ids.py`); the first one is 1. Before 17-Dec-2026 the counter was a private attribute of `Node`.
