# Population.to_json

Method of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

Returns the population and the state of the run as JSON-able data: a JSON checkpoint. Besides the individuals and a description of the grammar, it holds the state of the random generator, the global counters (nodes, parameters, individuals), the statistics of the built-in operators, and whatever the EA put in `ea_state`. Each individual also carries its phenotype, for the reader's convenience.

## Pseudocode

```text
X ← self.population_extra_parameters                                         # (1)
return {
    format: 'byron-population/1', byron_version: __version__,                # (2)
    grammar: signature(top_frame).description,                               # (2)
    generation, ea_state,                                                    # (2)
    extra_parameters: {k: v ∈ X | v is None, bool, int, float or str},       # (3)
    individuals: [i.to_json() | {phenotype: i.dump(X)} for i in individuals],  # (4)
    state: {rrandom: rrandom.to_json(),                                      # (5)
            counters: {node, parameter, individual},                         # (5)
            operators: {op.__name__: op.stats.to_json() for op in get_operators()}}  # (5)
}
```

## Steps

1. Get a copy of the population's extra parameters.
2. Record the format tag, the version of Byron, the description of the grammar from its signature, the generation, and the EA state.
3. Keep only the extra parameters whose value is a JSON scalar.
4. Serialize every individual and add its phenotype, dumped with the population's extra parameters (not with the canonic representation).
5. Save the state of `rrandom`, the three global counters (read through their mangled names), and the statistics of the built-in operators found by `get_operators()`; user operators are not included (known bug H4).
