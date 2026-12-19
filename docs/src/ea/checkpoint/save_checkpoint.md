> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# save_checkpoint

Function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Saves the status of a population and of its run as a JSON checkpoint (gzip-compressed if the name ends with `.gz`), under the given name, a template filled with the symbols of `CHECKPOINT_SYMBOLS` (`{generation}` becomes the generation of the population, `{date}` today's date, and so on; see `_symbols`); without a name, it uses the global option `$checkpoint_file`, or `checkpoint_{generation}.json` when that is `None`. With `phenotypes=False`, the phenotypes added for the reader are left out, making the file smaller. Parts of the population that cannot be serialized raise `SerializationError`.

## Pseudocode

```text
filename ← _numbered(_template(filename), population)                             # (1)
if phenotypes: population.save_json(filename)                                      # (2)
else:                                                                              # (3)
    data ← population.to_json()                                                    # (3)
    _strip_phenotypes(data)                                                        # (3)
    population.save_status(filename, data)                                         # (3)
log info "Saved population"                                                        # (4)
```

## Steps

1. Check the name and fill in its symbols with `_template` and `_numbered`, e.g. `checkpoint_7.json`; a malformed name, or an unknown symbol, raises `ByronError`.
2. With phenotypes, save the population through `Jsonable.save_json`.
3. Without them, serialize the population, drop the `phenotype` key of each individual (they are still computed), and write the data with `save_status`.
4. Log, at INFO level, the generation, the size and the file name.
