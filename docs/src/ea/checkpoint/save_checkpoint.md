# save_checkpoint

Function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Saves the status of a population and of its run as a JSON checkpoint (gzip-compressed if the name ends with `.gz`), under the given name, a template filled with the symbols of `CHECKPOINT_SYMBOLS` (`{generation}` becomes the generation of the population, `{date}` today's date, and so on; see `_symbols`); without a name, it uses the global option `$checkpoint_file`, or `checkpoint_{generation}.json` when that is `None`. The checkpoint is always complete: the grammar (the framework, from the top frame), the individuals with their phenotypes, the parameters and the state of the run; the option `phenotypes`, which could leave the phenotypes out, was removed on 20-Dec-2026. Parts of the population that cannot be serialized raise `SerializationError`.

## Pseudocode

```text
filename ← _numbered(_template(filename), population)                             # (1)
population.save_json(filename)                                                     # (2)
log info "Saved population"                                                        # (3)
```

## Steps

1. Check the name and fill in its symbols with `_template` and `_numbered`, e.g. `checkpoint_7.json`; a malformed name, or an unknown symbol, raises `ByronError`.
2. Save the whole population, phenotypes included, through `Jsonable.save_json`.
3. Log, at INFO level, the generation, the size and the file name.
