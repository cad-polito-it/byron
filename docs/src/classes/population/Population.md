# Population

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/population.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/population.py) |
| **Code time** | 26-Dec-2026 12:23:50 |
| **Commit** | [`de4cbf1`](https://github.com/cad-polito-it/byron/commit/de4cbf17145b14c2635315bffbe2353449dbf578) *feat(ea): show the operator picker table, inactive operators on request* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 12:23:50 |

## Overview

An ordered collection of [`Individual`](../individual/Individual.md)s for a given top frame, plus what a run needs around them: the generation counter, the extra parameters used to dump the individuals (`DEFAULT_EXTRA_PARAMETERS`, `DEFAULT_OPTIONS` and the ones given), the initial and the ordinary genetic operators, an optional memory of the individuals ever added, one per genotype, and `ea_state`, a dict where an EA keeps what it needs to resume. It iterates as `(index, individual)` pairs.

`to_json` and `from_json` save and restore the whole run (it is the checkpoint): individuals, grammar, random generator, counters, operator statistics and `ea_state`. Adding individuals (`+=`) starts a new generation; removing them (`-=`) is silent about those not present.

## `__init__`

Checks the arguments, merges the extra parameters over the defaults, and creates an empty population at generation −1, with a memory only if requested.

```python
def __init__(self, top_frame, extra_parameters=None, *, memory=False) -> None:
    assert check_valid_types(top_frame, SElement, subclass=True)
    assert extra_parameters is None or check_valid_type(extra_parameters, dict)
    self._top_frame = top_frame
    if extra_parameters is None:
        extra_parameters = dict()
    self._population_extra_parameters = DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | extra_parameters
    self._unsaved_parameters = tuple()  # already reported by to_json
    self._individuals = list()
    self.ea_state = dict()  # saved in JSON checkpoints
    self._generation = -1
    self._memory = set() if memory else None
```

### Known bugs

- **W2** (Weird): `DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS` are snapshotted here, so [`set_global_parameter()`](../../grammar/defaults/set_global_parameter.md) called after the population exists has no effect on it.

## `operators_gen0`

Property and setter: the initial genetic operators (initializers); the setter asserts that the list is not empty and copies it.

## `operators`

Property and setter: the genetic operators of the run; the setter asserts that the list is not empty and copies it.

## `top_frame`

Property: the top frame.

## `individuals`

Property: the list of individuals (not a copy).

## `population_extra_parameters`

Property: a copy of the extra parameters used to dump the individuals.

## `update_extra_parameters`

Sets some extra parameters over the current ones; the others keep their values, e.g., those loaded from a checkpoint.

```python
def update_extra_parameters(self, extra_parameters: dict) -> None:
    assert check_valid_type(extra_parameters, dict)
    self._population_extra_parameters |= extra_parameters
```

## `generation`

Property and setter: the current generation number.

## `__iter__`

Magic method: enumerates the individuals, as `(index, individual)`.

## `individuals_without_fitness`

Property: the `(index, individual)` pairs of the individuals without a fitness.

## `individuals_with_fitness`

Property: the `(index, individual)` pairs of the individuals with a fitness.

## `entropy`

Property: the Shannon entropy of the population, in bits ([`calculate_entropy`](../../tools/entropy/calculate_entropy.md)). The population is a single message: the symbols ([`Individual.symbols`](../individual/Individual.md#symbols)) of all the individuals, with their repetitions. A population of clones has the entropy of one of them.

```python
@property
def entropy(self) -> float:
    return calculate_entropy(i.symbols for i in self._individuals)
```

## `delta_entropies`

Property: the variation of the entropy caused by each individual, in the order of the individuals: the entropy of the population minus the entropy without that individual ([`calculate_delta_entropies`](../../tools/entropy/calculate_delta_entropies.md)). The higher, the more diversity the individual adds; it may be negative. It is calculated at each access from the current population.

```python
@property
def delta_entropies(self) -> list[float]:
    return calculate_delta_entropies([i.symbols for i in self._individuals])
```

## `__getitem__`

Magic method: an individual by index, or a list of them by slice.

## `__len__`

Magic method.

## `_count_components`

Static method: the number of weakly connected components of an individual without `NODE_ZERO`, that is, how many trees hang from it.

```python
@staticmethod
def _count_components(i: Individual) -> int:
    import networkx as nx

    G = nx.MultiDiGraph()
    G.add_edges_from(i.G.edges)
    G.remove_node(NODE_ZERO)
    return sum(1 for _ in nx.weakly_connected_components(G))
```

## `picker_stats`

Prints the internal status of the operator picker as a Rich table, with one row per active operator (the probability of being picked next, and the index of the bandit); with `inactive` it also shows, dimmed, those that cannot be picked. It reads what [`simple_ea`](../../ea/simple_ea/simple_ea.md) saves in `ea_state`, so it works on a population loaded from a checkpoint; without that state it logs a warning and returns. It returns nothing, so that a notebook does not show the table twice.

### Pseudocode

```text
state ← ea_state['operator_picker']                         # [1]
if not state: warn; return                                  # [1]
operators ← registered operators named in state['arms']     # [2]
picker ← OperatorPicker.from_saved(operators, init, state)  # [3]
print picker.table(inactive)                                # [4]
```

### Implementation

```python
def picker_stats(self, console=None, inactive=False) -> None:
    from byron.ea.operator_picker import OperatorPicker
    from byron.registry import match_operators
    from byron.status import get_operators

    # [step 1]
    state = self.ea_state.get('operator_picker')
    if not state:
        byron_logging.warning("Population: no state of the operator picker: expected a population evolved by simple_ea")
        return
    # [step 2]
    operators = list(match_operators(state['arms'], get_operators()).values())
    # [step 3]
    picker = OperatorPicker.from_saved(operators, self.ea_state.get('operator_picker_init', dict()), state)
    # [step 4]
    (console or Console()).print(picker.table(inactive=inactive))
```

## `to_json`

Returns the population and the state of the run as JSON-able data: format tag (`byron-population/1`), version, description of the grammar, generation, the extra parameters that are JSON scalars, `ea_state`, the individuals (each with its phenotype, for the reader; dumped first, as a dump numbers the counters that are saved) and the global state (random generator, counters, operator statistics). Extra parameters that are not scalars are not saved, and a user warning names them once.

### Pseudocode

```text
extra ← population extra parameters                            # [1]
unsaved ← sorted names of the non-scalar ones                  # [1]
if unsaved ≠ ∅ and unsaved ≠ last unsaved: user_warning        # [2]
last unsaved ← unsaved                                         # [2]
phenotypes ← dump of each individual                           # [3]
return {format, version, grammar, generation, scalar extras,   # [4]
        ea_state, individuals + phenotypes, global state}      # [4]
```

### Implementation

```python
def to_json(self) -> dict:
    from byron.grammar.signature import signature
    from byron.status import state_to_json

    # [step 1]
    extra_parameters = self.population_extra_parameters
    unsaved = tuple(sorted(k for k, v in extra_parameters.items() if not _is_json_scalar(v)))
    # [step 2]
    # reported once, not at every checkpoint
    if unsaved and unsaved != self._unsaved_parameters:
        user_warning(f"Population: the extra parameters {', '.join(unsaved)} are not saved: ...")
    self._unsaved_parameters = unsaved
    # [step 3]
    phenotypes = [i.create_phenotype(extra_parameters, real_nodes=True) for i in self._individuals]
    # [step 4]
    return {
        'format': POPULATION_FORMAT,
        'byron_version': __version__,
        'grammar': signature(self._top_frame).description,
        'generation': self._generation,
        'extra_parameters': {k: v for k, v in extra_parameters.items() if _is_json_scalar(v)},
        'ea_state': self.ea_state,
        'individuals': [
            i.to_json() | {'phenotype': p} for i, p in zip(self._individuals, phenotypes, strict=True)
        ],
        'state': state_to_json(),
    }
```

## `from_json`

Restores a population, and the state of its run if the data has it. The population must be new and for the current grammar. If the saved grammar differs, a warning lists the differences; individuals are rebuilt with the current grammar, and those that cannot be rebuilt or are not valid are dropped, with a warning that lists at most `MAX_REASONS` reasons. The global counters always move past the loaded ids, so new nodes and individuals never collide; the random generator and the statistics of the operators are restored only if the data holds them. Raises [`SerializationError`](../jsonable/SerializationError.md) if the data is not a serialized population.

### Pseudocode

```text
check format; assert the population is empty                  # [1]
if the saved grammar ≠ the current one: user_warning          # [2]
restore generation, extra parameters, ea_state                # [3]
for each saved individual: rebuild it; drop it if it fails    # [4]
    or is not valid, noting the reason                        # [4]
relink the lineage with the parents still present (weakref)   # [5]
add the individuals; warn about the dropped                   # [6]
state_from_json(state, nodes, individuals)                    # [7]
```

### Implementation

```python
def from_json(self, data: dict) -> None:
    import weakref
    from byron.grammar.signature import GrammarSignature, signature
    from byron.status import state_from_json

    # [step 1]
    if not isinstance(data, dict) or data.get('format') != POPULATION_FORMAT:
        raise SerializationError(f"Not a serialized Byron population: expected format {POPULATION_FORMAT!r}")
    assert not self._individuals, f"{PARANOIA_VALUE_ERROR}: Can't deserialize into a non-empty population"
    # [step 2]
    current = signature(self._top_frame)
    saved = GrammarSignature.from_description(data['grammar'])
    if saved != current:
        user_warning(
            f"Population: the saved grammar differs from the current one:\n{saved.summarize_diff(current)}\n" + "..."
        )
    # [step 3]
    self._generation = data['generation']
    self._population_extra_parameters |= data['extra_parameters']
    self.ea_state = data['ea_state']
    # [step 4]
    individuals, reasons = dict(), list()
    for d in data['individuals']:
        individual = Individual(self._top_frame)
        try:
            individual.from_json(d)
        except SerializationError as reason:
            reasons.append(f"individual {d['id']}: {reason}")
            continue
        if not individual.valid:
            reasons.append(f"individual {d['id']}: not valid in the current grammar")
            continue
        individuals[d['id']] = individual
    # [step 5]
    # the parents that are still in the population
    for d in data['individuals']:
        if d['id'] in individuals:
            parents = tuple(weakref.proxy(individuals[p]) for p in d['lineage']['parents'] if p in individuals)
            individuals[d['id']]._lineage = Lineage(individuals[d['id']].lineage.operator, parents)
    # [step 6]
    self._individuals.extend(individuals.values())
    if reasons:
        user_warning(f"Population: {len(reasons)} of {len(data['individuals'])} individuals were dropped:\n" + ...)
    # [step 7]
    # new nodes and individuals must never collide with the loaded ones
    state_from_json(
        data.get('state') or dict(),
        nodes=(n for i in self._individuals for n in i.genome),
        individuals=(i.id for i in self._individuals),
    )
```

## `_check_signatures`

Warns (does not fail) about the individuals whose recorded grammar signature differs from the current one.

```python
def _check_signatures(self, individuals) -> None:
    from byron.grammar.signature import signature

    current = signature(self._top_frame).digest
    strangers = [i for i in individuals if i.signature != current]
    if strangers:
        user_warning(f"Population: {len(strangers)} individual(s) come from a different grammar: ...")
```

## `__iadd__`

Adds individuals (`population += [...]`): finalizes them, which has no effect on the offspring of the operators, already finalized; starts a new generation, sets the birth of each to it and its apparent age to 0, appends them, and remembers them if there is a memory. Asserts (paranoia) that they are [`Individual`](../individual/Individual.md)s and consistent, and warns about those of a different grammar.

### Pseudocode

```text
assert types and run_paranoia_checks of each                 # [1]
_check_signatures(individuals)                               # [2]
generation += 1                                              # [3]
for each: finalize; age.birth ← generation; apparent_age ← 0; append   # [4]
if memory: memory ∪= individuals                             # [5]
return self                                                  # [6]
```

### Implementation

```python
def __iadd__(self, individual) -> Self:
    # [step 1]
    assert check_valid_types(individual, Sequence)
    assert all(check_valid_types(i, Individual) for i in individual)
    assert all(i.run_paranoia_checks() for i in individual)
    # [step 2]
    self._check_signatures(individual)
    # [step 3]
    self._generation += 1
    # [step 4]
    for i in individual:
        i.finalize()  # no effect on the offspring of the operators
        i.age.birth = self._generation
        i.age.apparent_age = 0
        self._individuals.append(i)
    # [step 5]
    if self._memory is not None:
        self._memory |= set(individual)
    # [step 6]
    return self
```

## `__isub__`

Removes individuals (`population -= [...]`); one that is not in the population is ignored. The individuals are told by identity, not by `==`, so another one with the same genotype stays. Asserts that they are [`Individual`](../individual/Individual.md)s and valid.

```python
def __isub__(self, individual) -> Self:
    assert check_valid_types(individual, Sequence)
    assert all(check_valid_types(i, Individual) for i in individual)
    assert all(i.valid for i in individual), f"{PARANOIA_VALUE_ERROR}: invalid individual"
    victims = {id(i) for i in individual}
    self._individuals[:] = [i for i in self._individuals if id(i) not in victims]
    return self
```

## `__str__`

Magic method.

## `dump_individual`

Returns the phenotype of an individual (given by index or object): with the extra parameters of the population overridden by those given. If the result is the standard parameters, the text is [`Individual.phenotype`](../individual/Individual.md#phenotype), which is cached; otherwise, it is created at every call.

```python
def dump_individual(self, ind, extra_parameters=None) -> str:
    if isinstance(ind, int):
        ind = self.individuals[ind]
    if extra_parameters is None:
        extra_parameters = dict()
    assert extra_parameters is None or check_valid_type(extra_parameters, dict)
    parameters = self.population_extra_parameters | extra_parameters
    if parameters == DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS:
        return ind.phenotype
    return ind.create_phenotype(parameters)
```

### Known bugs

- **L30** (Low): the first evaluation, or every call with extra parameters other than the standard ones, clones and relabels the individual (`canonic_representation`).

## `evaluate`

Not implemented: it raises `NotImplementedError` at once, and the lines after the `raise` (which use an attribute `_evaluator` that does not exist) are dead code. Evaluators are called by the EA on the population instead.

### Known bugs

- **L35** (Low): dead code: it raises `NotImplementedError` first, and the rest uses a non-existent `_evaluator`.

## `sort`

Sorts the individuals in place by Pareto fronts: each front holds the individuals that no remaining one dominates (with a total order, those whose fitness is equal to or better than that of all the others; if a cyclic dominance leaves no such individual, all the remaining ones form the last front); within a front they are sorted by fitness, with the newer individual (higher id) first among equals. Individuals with the same genotype are all kept.

### Pseudocode

```text
remaining ← list of individuals; sorted ← []                          # [1]
while remaining:                                                      # [2]
    front ← {i : ¬∃ j ∈ remaining, f(j) ≠ f(i) ∧ f(j) ≻ f(i)}         # [2]
    if front = ∅: front ← remaining                                   # [2]
    remaining ← remaining − front                                     # [3]
    sorted += sort(front by (fitness, −id))                           # [4]
individuals ← sorted                                                  # [5]
```

### Known bugs

- **L30** (Low): every pair of individuals is compared per front.

### Implementation

```python
def sort(self) -> None:
    # NOTE[GX]: fix M12, a front is made of the individuals that nothing
    # dominates, so it is never empty for a partial order (24-dec-2026)
    sorted_: list[Individual] = list()
    # [step 1]
    individuals = list(self._individuals)
    # [step 2]
    while individuals:
        pareto = [
            i1
            for i1 in individuals
            if not any(i1.fitness != i2.fitness and i2.fitness >> i1.fitness for i2 in individuals)
        ]
        # a cyclic dominance would leave no front: take everybody, to end
        pareto = pareto or individuals
        # [step 3]
        taken = {id(i) for i in pareto}
        individuals = [i for i in individuals if id(i) not in taken]
        # [step 4]
        sorted_ += sorted(pareto, key=lambda i: (i.fitness, -i.id))
    # [step 5]
    self._individuals = sorted_
```

## `aging`

Increases the apparent age of all the individuals except the first `num_heroes`, which are spared.

```python
def aging(self, step: int = 1, num_heroes: int | None = None) -> None:
    for i in self._individuals[num_heroes:]:
        i.aging(step)
```

## `get_elders`

Returns the individuals, except the first `num_heroes`, whose apparent age is above `lifespan`.

```python
def get_elders(self, lifespan, num_heroes=None) -> list[Individual]:
    return [i for i in self._individuals[num_heroes:] if i.age.apparent_age > lifespan]
```

## `life_cycle`

Ages the individuals, then removes the elders.

```python
def life_cycle(self, lifespan, step=1, num_heroes=None) -> None:
    self.aging(step, num_heroes)
    self -= self.get_elders(lifespan, num_heroes)
```
