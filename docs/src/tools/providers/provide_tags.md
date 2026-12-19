> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# provide_tags

Function, defined in `src/byron/tools/providers.py`.

## Overview

Makes sure that some computed node attributes ("tags", such as `_path` and `_typepath`) are present in a genome, by running their provider functions if they were not run yet. The providers already run are remembered in the graph attribute `_providers`. It returns `True` if no provider had to run, i.e., all the tags were already available. `global_reference` uses it to find the paths of the candidate targets.

## Pseudocode

```text
result ← True                                                      # (1)
for tag in desired_tags:                                           # (2)
    assert tag ∈ KNOWN_PROVIDERS                                   # (2)
    p ← KNOWN_PROVIDERS[tag]                                       # (2)
    if force or p ∉ G.graph._providers:                            # (3)
        p(G);  G.graph._providers += {p};  result ← False          # (3)
return result                                                      # (4)
```

## Steps

1. Assume that nothing needs to be computed.
2. For each requested tag, look up its provider in `KNOWN_PROVIDERS`; in paranoia mode, an unknown tag raises `AssertionError`, otherwise `KeyError`.
3. If `force` is true, or the provider is not recorded in the genome's `_providers` set, run it on the genome, record it, and note that something was computed. The set is reset when an individual's genome is created, but not when the genome changes, so callers must pass `force=True` after an edit.
4. Return whether all the tags were already provided.
