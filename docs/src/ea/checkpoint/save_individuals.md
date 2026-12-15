# save_individuals

Function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Saves some individuals of a population, e.g. the best ones, in the format of a checkpoint but without the state of the run: the grammar, the generation and the extra parameters are saved, the random generator, the operator statistics and `ea_state` are not, so a run cannot be resumed from the file. `indices` picks individuals by position, in that order, each once; otherwise `top_n` takes the first ones, the fittest when the population is sorted, as the EAs return it; with neither, all are saved. Parents that are not saved are not recorded in the lineage.

## Pseudocode

```text
if indices given: S ← [population[i] for i in indices]                      # (1)
elif top_n given: S ← population.individuals[:top_n]                        # (1)
else: S ← population.individuals                                            # (1)
data ← population.to_json()                                                 # (2)
data.individuals ← [data of each distinct id of S, in order]                # (3)
data.ea_state ← {};  data.state ← {counters: data.state.counters}           # (4)
if not phenotypes: _strip_phenotypes(data)                                  # (5)
population.save_status(filename, data)                                      # (6)
log info "Saved n of m individuals"                                         # (7)
```

## Steps

1. Select the individuals: by index, by rank, or all. An index out of range raises `IndexError`.
2. Serialize the whole population, to get the header (format, version, grammar, generation, extra parameters) and the data of each individual.
3. Keep only the data of the selected individuals, in the order of the selection, dropping repeated ids.
4. Drop what belongs to the run: `ea_state`, the random generator and the operator statistics. The global counters stay, so that loading never reuses an id.
5. Without phenotypes, remove them.
6. Write the file with `save_status`: JSON, compressed if the name ends with `.gz`, through a temporary file.
7. Log, at INFO level, how many individuals were saved, the generation and the file name.
