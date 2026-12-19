> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# state_to_json

Function, defined in `src/byron/sys.py`.

## Overview

Returns the state of the process, as JSON-able data, to resume a run: the random generator, the counters of the ids (`IDS`) and the statistics of the operators. Nothing in it belongs to a population: a checkpoint saves it with the population, under `state` (`Population.to_json`). Added on 17-Dec-2026; the format is the same as before, when `Population.to_json` built it itself.

## Pseudocode

```text
return {rrandom: rrandom.to_json(), counters: IDS.to_json(),            # (1)
        operators: {op.__name__: op.stats.to_json() for op in get_operators()}}  # (1)
```

## Steps

1. Collect the state of the random generator, the counters of the persistent ids, and the statistics of every operator listed by `get_operators`, built-in and registered.
