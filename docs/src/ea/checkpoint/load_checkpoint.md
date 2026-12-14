# load_checkpoint

Function, defined in `/src/byron/ea/checkpoint.py`.

## Overview

Loads a JSON checkpoint into a new population of the given top frame, to resume a run. The grammar must be built again, by the same code, before loading; if it differs, `Population.from_json` warns and drops the individuals that cannot be rebuilt. With `restore_state=False`, the random generator and the operator statistics are not restored, but the global counters still move past the loaded ids.

## Pseudocode

```text
filename ← filename or Population.DEFAULT_FILENAME                         # (1)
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

1. Default the file name to `byron-status.json`.
2. Create an empty population for the top frame.
3. With `restore_state`, load everything through `Jsonable.load_json`.
4. Otherwise, read the data and replace its `state` with just the saved counters, so that the generator and the statistics are left as they are; then restore the population.
5. Log, at INFO level, the generation, the size and the file name, and return the population, with its generation and `ea_state`.
