> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# load_checkpoint

Function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Loads a JSON checkpoint into a new population of the given top frame, to resume a run. A name with symbols, such as `{generation}`, and the default name, select the latest existing file it matches (see `Checkpointer.latest`). The grammar must be built again, by the same code, before loading; if it differs, `Population.from_json` warns and drops the individuals that cannot be rebuilt. With `restore_state=False`, the random generator and the operator statistics are not restored, but the global counters still move past the loaded ids.

## Pseudocode

```text
template ← _template(filename)                                             # (1)
if _fields(template) ≠ ∅:                                                  # (1)
    filename ← Checkpointer(template).latest                               # (1)
    if filename is None: raise ByronError                                  # (1)
else: filename ← Path(template)                                            # (1)
P ← Population(top_frame)                                                  # (2)
if restore_state: P.load_json(filename)                                    # (3)
else:                                                                      # (4)
    data ← Population.load_status(filename)                                # (4)
    if data is a dict: data.state ← {counters: saved counters or {}}       # (4)
    P.from_json(data)                                                      # (4)
log info "Loaded population"                                               # (5)
return P                                                                   # (5)
```

## Steps

1. Resolve the file name: without a name, the global option `$checkpoint_file`, or `checkpoint_{generation}.json` if it is `None`; a name with symbols stands for the latest existing file it matches (found by `Checkpointer.latest`), and a `ByronError` is raised if there is none, or if the name is malformed or has an unknown symbol.
2. Create an empty population for the top frame.
3. With `restore_state`, load everything through `Jsonable.load_json`.
4. Otherwise, read the data and replace its `state` with just the saved counters, so that the generator and the statistics are left as they are; then restore the population.
5. Log, at INFO level, the generation, the size and the file name, and return the population, with its generation and `ea_state`.
