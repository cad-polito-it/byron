> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.to_json

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Returns the population and the state of the run as JSON-able data: a JSON checkpoint. Besides the individuals and a description of the grammar, it holds the state of the random generator, the global counters (nodes, parameters, individuals), the statistics of the built-in operators, and whatever the EA put in `ea_state`. Each individual also carries its phenotype, for the reader's convenience.

## Pseudocode

```text
X ← self.population_extra_parameters                                         # (1)
U ← sorted keys of X whose value is not a JSON scalar                        # (3)
if U and U ≠ self._unsaved_parameters: warn;  self._unsaved_parameters ← U   # (3)
return {
    format: 'byron-population/1', byron_version: __version__,                # (2)
    grammar: signature(top_frame).description,                               # (2)
    generation, ea_state,                                                    # (2)
    extra_parameters: {k: v ∈ X | _is_json_scalar(v)},                       # (3)
    individuals: [i.to_json() | {phenotype: i.dump(X)} for i in individuals],  # (4)
    state: state_to_json()                                                   # (5)
}
```

## Steps

1. Get a copy of the population's extra parameters.
2. Record the format tag, the version of Byron, the description of the grammar from its signature, the generation, and the EA state.
3. Keep only the extra parameters whose value is a JSON scalar (`_is_json_scalar`). The others are not saved, and fall back to the global defaults when the checkpoint is loaded, so a `user_warning` names them, once for each set of such keys, not at every generation; before 18-Dec-2026 they were dropped silently (known bug L34).
4. Serialize every individual and add its phenotype, dumped with the population's extra parameters (not with the canonic representation).
5. Save the state of the process with `byron.sys.state_to_json`: the random generator, the counters of the ids of nodes, parameters and individuals (`IDS`), and the statistics of the operators. Nothing in it belongs to the population; it is embedded here because a checkpoint is a saved population. The format did not change when the state moved to `byron.sys` (17-Dec-2026).
