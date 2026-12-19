> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Checkpointer.save

Method of `Checkpointer`, defined in `src/byron/ea/checkpoint.py`.

## Overview

Saves the checkpoint of the current generation and, only once it is saved, deletes the previous one if it had a different name: with the default `checkpoint_{generation}.json`, saving `checkpoint_8.json` deletes `checkpoint_7.json`. A failure produces an error message and a warning, and the run goes on without the checkpoint.

## Pseudocode

```text
if template is None: return                                          # (1)
f ← _numbered(template, population)                                # (2)
try: population.save_json(f);  log debug                            # (3)
on any exception e: log error;  runtime_warning;  return             # (4)
if previous is not None and previous ≠ f: delete previous            # (5)
previous ← f                                                         # (5)
```

## Steps

1. Do nothing if checkpoints are disabled.
2. Build the file name, filling in the symbols of the template, such as `{generation}`.
3. Save the population; the file is written to a temporary name and renamed when complete.
4. On any error, log it, emit a `runtime_warning`, and return, keeping the previous checkpoint.
5. Delete the previous checkpoint if it is a different file, and remember the new one.
