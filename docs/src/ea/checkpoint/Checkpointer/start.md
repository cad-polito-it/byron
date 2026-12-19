> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Checkpointer.start

Method of `Checkpointer`, defined in `src/byron/ea/checkpoint.py`.

## Overview

Decides the population an EA starts from. With `resume` (`True` for the latest checkpoint, or a file name), it loads the checkpoint into a new population and returns it; without it, it returns `population` unchanged, but refuses to start if a checkpoint of this run already exists, so that a run is never overwritten by accident.

## Pseudocode

```text
if resume:                                                                 # (1)
    assert population is None                                              # (1)
    f ← self.latest if resume is True else Path(resume)                    # (2)
    if f is None or f does not exist: raise ByronError                     # (2)
    self._previous ← f;  log info "Resuming"                               # (3)
    P ← Population(top_frame);  P.load_json(f);  return P                  # (4)
if self.latest is not None: raise ByronError                               # (5)
return population                                                          # (6)
```

## Steps

1. When resuming, check in paranoia mode that no starting population was also given.
2. Choose the file: the latest checkpoint, or the given one; raise `ByronError` if there is none, suggesting to run without `resume`.
3. Remember it as the previous checkpoint (so that it is deleted when a new one is saved under a different name), and log it.
4. Load it into a new population, restoring the state of the run, and return it.
5. When not resuming, raise `ByronError` if a checkpoint exists, suggesting `resume=True` or removing the file.
6. Otherwise return the given population, possibly `None`.
