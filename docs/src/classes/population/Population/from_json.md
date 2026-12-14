# Population.from_json

Method of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

Restores, in place, a population saved by `to_json`, and the state of its run if the data holds it. The population must be new, for the current grammar. If the saved grammar differs, a warning lists the differences; individuals are rebuilt with the elements of the current grammar, and those that cannot be rebuilt or are not valid are dropped with a warning. The global counters always move past the loaded ids.

## Pseudocode

```text
if data is not a dict with format 'byron-population/1': raise SerializationError  # (1)
assert the population is empty                                                    # (1)
if saved grammar ≠ signature(top_frame): user_warning(diff)                       # (2)
generation ← data.generation;  extra parameters |= data.extra_parameters          # (3)
ea_state ← data.ea_state                                                          # (3)
for d in data.individuals:                                                        # (4)
    I ← Individual(top_frame)                                                     # (4)
    try I.from_json(d) on SerializationError: note the reason; continue           # (4)
    if not I.valid: note the reason; continue                                     # (4)
    loaded[d.id] ← I                                                              # (4)
for d in data.individuals with d.id ∈ loaded:                                     # (5)
    loaded[d.id].lineage ← Lineage(operator, weak proxies of the loaded parents)  # (5)
append the loaded individuals                                                     # (6)
if any reason: user_warning(count and first 5 reasons)                            # (6)
counters ← max(current, saved, largest loaded id) for node, parameter, individual # (7)
if state has rrandom: rrandom.from_json(state.rrandom)                            # (8)
for op in get_operators(): restore op.stats if saved                              # (8)
```

## Steps

1. Raise `SerializationError` unless `data` is a dictionary with the expected format tag; in paranoia mode, check that the population has no individuals.
2. Rebuild the saved grammar signature from its description and compare it with the current one; if they differ, emit a `user_warning` with a summary of the differences.
3. Restore the generation, merge the saved extra parameters over the current ones, and restore the EA state.
4. Rebuild each individual in a new `Individual` of the current top frame. Those that fail with `SerializationError` or are not valid in the current grammar are dropped, and the reason is noted.
5. Restore the lineages: the operator found by `Individual.from_json`, and as parents weak proxies to the loaded individuals whose ids are listed; parents not in the population are omitted.
6. Add the loaded individuals, in the saved order, and warn about the dropped ones, listing at most 5 reasons.
7. Move each global counter past the loaded ids: the node counter past the saved counter and every loaded node id, the parameter counter past the saved one, the individual counter past the saved one and every loaded id.
8. If the data has a `state`, restore the random generator and the statistics of the built-in operators that were saved.
