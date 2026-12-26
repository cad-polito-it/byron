# Individual

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/individual.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/individual.py) |
| **Code time** | 26-Dec-2026 22:17:47 |
| **Commit** | [`f5cb4ca`](https://github.com/cad-polito-it/byron/commit/f5cb4ca7b3dc9e1badb1d80ceface7455c5d0ad5) *feat(framework)!: type alternatives by their members, add the + notation (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 22:17:47 |

## Overview

An individual: a genotype and its fitness. The genotype is a forest stored in a NetworkX `MultiDiGraph`, each tree a chunk of code, plus the grammar needed to check its structural correctness. All the roots hang from `NODE_ZERO`, so technically it is a single tree. Edges of `_type=SYNTAX` form the syntactic tree; edges of `_type=LINK` store the structural parameters (references), so the genome is a weakly connected multigraph that may contain loops. Frames are classes; their instances live as the `_selement` attribute of the nodes.

An individual is created from the top frame, and managed by a [`Population`](../population/Population.md). Its genotype is final once it is *finalized* (see [`finalize`](#finalize)): from then on its [`phenotype`](#phenotype) is cached, and its fitness can be set. The fitness is set once (the setter also updates the statistics of the operator that created it, through its [`Lineage`](Lineage.md) and [`Brood`](Brood.md)); `genome` replaces the graph of an individual not finalized. The part of the drawing methods lives in `src/byron/classes/_individual_as.py` (`as_forest`, `as_lgp`, [`_draw_forest`](../_individual_as/_draw_forest.md), [`_draw_lgp`](../_individual_as/_draw_lgp.md), [`_lgp_columns`](../_individual_as/_lgp_columns.md)) and is imported into the class body.

## `__init__`

Creates the individual: a new id, and either the given genome or a new graph that holds only `NODE_ZERO` (with a [`MacroZero`](../readymade_macros/MacroZero.md)). The signature of the grammar is recorded in the genome if absent, so individuals of a different grammar can be detected.

### Pseudocode

```text
id ← next individual id                                   # [1]
if genome given: use it                                   # [2]
else: new graph, NODE_ZERO ← MacroZero, no providers      # [2]
if no signature: record signature(top_frame).digest       # [3]
fitness, lineage, fingerprint, symbols, phenotype ← ∅; age ← Age(); not finalized   # [4]
```

### Implementation

```python
def __init__(self, top_frame, genome=None):
    # [step 1]
    self._id = IDS.next('individual')
    # [step 2]
    if genome:
        self._genome = genome
    else:
        self._genome = nx.MultiDiGraph(top_frame=top_frame)
        self._genome.add_node(NODE_ZERO, _selement=MacroZero(), _type=MACRO)
        self._genome.graph[ATTRIBUTE_PROVIDERS] = set()
    # [step 3]
    # imported here to avoid a circular import
    if ATTRIBUTE_SIGNATURE not in self._genome.graph:
        from byron.grammar.signature import signature

        self._genome.graph[ATTRIBUTE_SIGNATURE] = signature(top_frame).digest
    # [step 4]
    self._fitness = None
    self._lineage = None
    self._age = Age()
    self._finalized = False
    self._fingerprint = None
    self._symbols = None
    self._phenotype = None
```

## `__str__`

Writes the id (bold `𝐢` if finalized, else `𝕚`), the fitness (read from `_fitness`, as the getter asserts it is set) and the age.

## `__eq__`

Magic method: two individuals are equal if they have the same genotype, i.e., the same [`fingerprint`](#fingerprint), so a clone is equal to its original. The fitness does not affect the result: two equal individuals may have different fitnesses, e.g., with a noisy fitness function. To tell whether two names refer to the same individual, use `is`.

```python
def __eq__(self, other) -> bool:
    if self is other:
        return True
    if not isinstance(other, Individual):
        return NotImplemented
    return self.fingerprint == other.fingerprint
```

## `__hash__`

Magic method: the hash of the [`fingerprint`](#fingerprint), so that equal individuals have the same hash, and a set keeps only one of them. Asserts (paranoia) that the individual is finalized, as the hash of a genotype that may still change is not stable.

```python
def __hash__(self) -> int:
    assert self.finalized, ...
    return hash(self.fingerprint)
```

## `size`

Property: approximate memory of the individual in bytes: the shallow sizes (`sys.getsizeof`) of the object, lineage and fitness, of the nodes and edges, and of the values stored in the nodes. Objects shared with other individuals, such as the classes of the grammar, are not counted.

```python
@property
def size(self) -> int:
    s = sys.getsizeof(self) + sys.getsizeof(self._lineage) + sys.getsizeof(self._fitness)
    s += sum(sys.getsizeof(n) for n in self._genome.nodes) + sum(sys.getsizeof(e) for e in self._genome.edges)
    s += sum(sys.getsizeof(v) for _, data in self._genome.nodes(data=True) for v in data.values())
    return s
```

## `id`

Property: the id of the individual.

## `finalized`

Property: `True` if the genotype is final (see [`finalize`](#finalize)). A finalized individual may still have no fitness. Until 26-Dec-2026 it told whether the fitness was set, as `has_fitness` does now.

## `has_fitness`

Property: `True` if the fitness has been set, i.e., if the individual has been evaluated.

## `phenotype`

Property: the text of the program with the standard parameters, as given by [`create_phenotype`](#create_phenotype). It is cached only if the individual is finalized, in `_phenotype`, with the parameters used, so it is rebuilt if the global parameters change. The text is created at the first access, not by `finalize`, because the grammar may use extra parameters that only the population knows. The header of a cached text holds the time of its creation, usually that of the evaluation.

```python
@property
def phenotype(self) -> str:
    if not self._finalized:
        return self.create_phenotype()
    parameters = DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS
    if self._phenotype is None or self._phenotype[0] != parameters:
        self._phenotype = parameters, self.create_phenotype()
    return self._phenotype[1]
```

## `valid`

Property: `True` if every node's element says it is valid (`is_valid`) for its [`NodeView`](../node_view/NodeView.md).

```python
@property
def valid(self) -> bool:
    return all(
        self.genome.nodes[n]['_selement'].is_valid(NodeView(NodeReference(self._genome, n))) for n in self._genome
    )
```

## `clone`

Property: a deep copy with a new id, a fresh age and no fitness, whose lineage has no operator and the original as the only parent. The fitness, the lineage and the cached fingerprint of the original are put aside during the copy, so they are not copied, and the labels of the nodes are reset. The copy is not finalized and has no cached fingerprint or phenotype, so it can be modified.

### Pseudocode

```text
put aside fitness, lineage and fingerprint of self; clear them   # [1]
new ← deepcopy(self)                                     # [2]
restore fitness, lineage and fingerprint of self         # [3]
new.id ← next id; new.age ← Age()                        # [4]
new.lineage ← Lineage(None, (self,))                     # [4]
new is not finalized, and has no cached phenotype        # [4]
reset the labels of the genome of new; return new        # [5]
```

### Known bugs

- **W1** (Weird): every clone consumes an individual id, including the temporary `canonic_representation` built for each phenotype, and carries an operator-less lineage with a strong reference to the parent.

### Implementation

```python
@property
def clone(self) -> Individual:
    # [step 1]
    scratch = self._fitness, self._lineage, self._fingerprint, self._symbols
    self._fitness, self._lineage, self._fingerprint, self._symbols = None, None, None, None
    # [step 2]
    new = deepcopy(self)
    # [step 3]
    self._fitness, self._lineage, self._fingerprint, self._symbols = scratch
    # [step 4]
    new._id = IDS.next('individual')
    new._age = Age()
    new._lineage = Lineage(None, (self,))
    new._finalized, new._phenotype = False, None
    # [step 5]
    Node.reset_labels(new.genome)
    return new
```

## `canonic_representation`

Property: a clone whose nodes are relabeled in canonical form, so that equivalent genomes give the same drawing and phenotype. The clone is finalized if the individual is, and shares its cached fingerprint, as the genotype is the same. Used by `create_phenotype`, `as_forest` and `as_lgp`.

```python
@property
def canonic_representation(self) -> Individual:
    new = self.clone
    new._genome = Node.relabel_to_canonic_form(new._genome)
    new._finalized, new._fingerprint = self._finalized, self._fingerprint
    return new
```

### Known bugs

- **L30** (Low): every phenotype created clones and relabels the individual, a performance hot spot.
- **W1** (Weird): the clone consumes an individual id.

## `nodes`

Property: all the node indexes, `NODE_ZERO` included, in reliable order ([`select_nodes`](../../tools/selector/select_nodes.md)); asserts first that the syntactic tree is a tree.

## `nx_nodes`

Property: the NetworkX node view of the genome.

## `top_frame`

Property: the top frame class, stored in the graph.

## `signature`

Property: the digest of the signature of the grammar, stored in the genome.

## `G`

Property: the underlying `MultiDiGraph`, same as `genome` (kept for compatibility; a `TODO` asks for a deprecation warning).

## `genome`

Property and setter: the genome. The setter replaces the graph, and asserts that the individual is not finalized. The genome is freed with its individual, unless the caller still uses it: at once if it has no references, otherwise by the garbage collector of Python, as the parameters that hold the references refer to the genome that contains them.

```python
@genome.setter
def genome(self, new_genome) -> None:
    assert self._check_not_finalized("replace the genome")
    self._genome = new_genome
```

## `lineage`

Property: the [`Lineage`](Lineage.md), or `None`.

## `fingerprint`

Property: what the genome holds regardless of the ids of its nodes. For each node, in preorder of the trees hung from `NODE_ZERO`, it is the class of the element, the form it takes if it is an alternative of macros (`form_path`), the number of children, and the parameters sorted by key: a plain value by its `repr`, a reference by the preorder position of its target, and `None` for a number assigned by the dump. Two individuals with the same fingerprint encode the same program, so an operator whose offspring has the fingerprint of a parent made a no-op. It is what `==` compares (see [`__eq__`](#__eq__)). It is cached only if the individual is finalized; otherwise, it is built at each access.

```python
@property
def fingerprint(self) -> tuple:
    if not self._finalized:
        return self._compute_fingerprint()
    if self._fingerprint is None:
        self._fingerprint = self._compute_fingerprint()
    return self._fingerprint
```

## `_compute_fingerprint`

Builds the [`fingerprint`](#fingerprint) from the genome, ignoring the cached one: the entries of the nodes ([`_node_fingerprint`](#_node_fingerprint)), in preorder, with the targets of the references given by their positions. Used by the property, by [`finalize`](#finalize), and by [`_check_unchanged`](#_check_unchanged).

### Pseudocode

```text
nodes ← select_nodes(G, include_zero)                    # [1]
position ← {n: preorder index}                           # [1]
children ← number of SYNTAX edges out of each node       # [2]
return the entry of each node, targets by position       # [3]
```

### Implementation

```python
def _compute_fingerprint(self) -> tuple:
    # [step 1]
    G = self._genome
    nodes = list(select_nodes(G, include_zero=True))
    position = {n: i for i, n in enumerate(nodes)}
    # [step 2]
    children = Counter(u for u, _, t in G.edges(data='_type') if t == SYNTAX)
    # [step 3]
    return tuple(self._node_fingerprint(n, children[n], position.get) for n in nodes)
```

## `_node_fingerprint`

Builds the entry of a node: the class of its element, the form it takes if it is an alternative of macros, its number of children, and its parameters sorted by key. `describe_target` tells how to write the target of a reference: [`_compute_fingerprint`](#_compute_fingerprint) gives its position, [`_compute_symbols`](#_compute_symbols) the class of its element.

```python
def _node_fingerprint(self, node: int, num_children: int, describe_target: Callable[[int], Any]) -> tuple:
    attributes = self._genome.nodes[node]
    parameters = tuple(
        # NOTE[GX]: a number assigned by the dump tells nothing
        # about the program (26-dec-2026)
        (k, None if p.is_numbered_at_dump else repr(p.value) if p.reference is None else describe_target(p.value))
        for k, p in sorted(attributes.items())
        if isinstance(p, ParameterABC)
    )
    selement = attributes['_selement']
    # NOTE[GX]: the form of an alternative of macros too (25-dec-2026)
    form = tuple(selement.form_path) if isinstance(selement, MacroAlternative) else ()
    return type(selement), form, num_children, parameters
```

## `symbols`

Property: the individual as a message, i.e., a `Counter` with the number of occurrences of each symbol, for the [entropy of the population](../population/Population.md#entropy). Each node, `NODE_ZERO` included, gives:

- the hash of its *full* fingerprint: its position in preorder, and its entry in the [`fingerprint`](#fingerprint);
- one symbol for each path that goes up from it: the node, the node and its parent, and so on up to `NODE_ZERO`. In a path, the entries hold no positions: neither that of the node nor those of the targets of its references, given by the class of their elements.

So a node at depth *d* gives *d* + 2 symbols, two clones have the same symbols, and code that is moved keeps some of them. The symbols are hashes, and change from one process to another; the entropy does not. The counter is cached only if the individual is finalized, and must not be modified.

```python
@property
def symbols(self) -> Counter[int]:
    if not self._finalized:
        return self._compute_symbols()
    if self._symbols is None:
        self._symbols = self._compute_symbols()
    return self._symbols
```

## `_compute_symbols`

Builds the [`symbols`](#symbols) from the genome, ignoring the cached ones. The hash of a path is made of the entry of the node and the hash of the shorter path that starts from its parent, so the tuples of entries are never built.

### Pseudocode

```text
nodes ← select_nodes(G, include_zero)                                    # [1]
parent, children, type_ ← from the SYNTAX edges and the elements         # [1]
symbols ← hash of (position, entry) for each entry of the fingerprint    # [2]
for node in nodes:                                                       # [3]
    fp ← entry of the node, targets by class                             # [3]
    paths[node] ← hash(fp), and hash(fp, p) for p ∈ paths[parent]        # [4]
    symbols += paths[node]                                               # [4]
return symbols
```

### Implementation

```python
def _compute_symbols(self) -> Counter[int]:
    # NOTE[GX]: fix M3, the symbols held the ids of the nodes, which are
    # unique, so not even two clones shared them (26-dec-2026)
    # [step 1]
    G = self._genome
    nodes = list(select_nodes(G, include_zero=True))
    syntax = [(u, v) for u, v, t in G.edges(data='_type') if t == SYNTAX]
    parent = {v: u for u, v in syntax}
    children = Counter(u for u, _ in syntax)
    type_ = {n: type(G.nodes[n]['_selement']) for n in nodes}
    # [step 2]
    symbols = Counter(hash(entry) for entry in enumerate(self.fingerprint))
    # the symbols of the paths from each node, the shortest first; a path
    # is the node and a path of its parent, which comes first in preorder,
    # so chaining the hashes avoids building the tuples
    paths: dict[int, list[int]] = dict()
    for node in nodes:
        # [step 3]
        fingerprint = self._node_fingerprint(node, children[node], type_.get)
        # [step 4]
        above = paths[parent[node]] if node in parent else []
        paths[node] = [hash((fingerprint,)), *(hash((fingerprint, path)) for path in above)]
        symbols.update(paths[node])
    return symbols
```

## `age`

Property and setter: the [`Age`](Age.md); the setter asserts that it is not `None`.

## `fitness`

Property: the fitness; asserts that it is set.

## `_check_fitness`

Paranoia helper of the setter: checks that the value is a [`FitnessABC`](../fitness/FitnessABC.md) that the individual is finalized, that the fitness has not been set yet, and that the genotype has not changed since it was finalized. Always returns `True`.

```python
def _check_fitness(self, value) -> bool:
    check_valid_types(value, FitnessABC)
    assert self.finalized, ...
    assert not self.has_fitness, ...
    return self._check_unchanged()
```

## `_check_unchanged`

Paranoia helper: checks that the genotype has not changed since [`finalize`](#finalize), by comparing the [`fingerprint`](#fingerprint) cached then with the one of the current genome. Always returns `True`.

```python
def _check_unchanged(self) -> bool:
    assert self._fingerprint is None or self._fingerprint == self._compute_fingerprint(), ...
    return True
```

## `_check_not_finalized`

Paranoia helper of the methods that modify the genotype: checks that the individual is not finalized; `action` names what was asked, for the message. Always returns `True`.

```python
def _check_not_finalized(self, action: str) -> bool:
    assert not self.finalized, ...
    return True
```

## `fitness` (setter)

Sets the fitness (once) and updates the statistics of the operator that created the individual. The success and the failure of an operator are counted once per call, not per offspring, through the [`Brood`](Brood.md) shared by the offspring.

### Pseudocode

```text
assert the value is a valid fitness, not set yet, and the individual is finalized   # [1]
fitness ← value                                           # [1]
if no lineage or no operator: log DEBUG; return           # [2]
parents ← fitness of the evaluated parents still alive    # [3]
if parents and brood:                                     # [4]
    better ← value ≻ every parent                         # [4]
    brood.all_worse ← brood.all_worse ∧ value ≺ every parent   # [4]
    brood.evaluated += 1                                  # [4]
    if better and no success yet: brood.succeeded ← ⊤; operator.successes += 1   # [5]
    elif brood.evaluated = brood.size and brood.all_worse: operator.failures += 1   # [6]
log DEBUG                                                 # [7]
```

### Implementation

```python
@fitness.setter
def fitness(self, value) -> None:
    # [step 1]
    assert self._check_fitness(value)
    self._fitness = value
    # [step 2]
    if self._lineage is None or self._lineage.operator is None:
        byron_logging.debug("Individual: Fitness of %s is %s", self, value)
        return
    # [step 3]
    # a parent may be gone (weak reference)
    parents = list()
    for parent in self._lineage.parents:
        try:
            if parent.has_fitness:
                parents.append(parent.fitness)
        except ReferenceError:
            pass
    # NOTE[GX]: success and failure are counted once per call, not per
    # offspring: a success when an offspring is better than every parent,
    # a failure when all the offspring are worse than every parent; the
    # offspring of a call share their brood (22-dec-2026)
    brood = self._lineage.brood
    # [step 4]
    if parents and brood is not None:
        better = all(value >> f for f in parents)
        brood.all_worse &= all(value << f for f in parents)
        brood.evaluated += 1
        if better and not brood.succeeded:
            # [step 5]
            brood.succeeded = True
            self._lineage.operator.stats.successes += 1
        elif brood.evaluated == brood.size and brood.all_worse:
            # [step 6]
            self._lineage.operator.stats.failures += 1
    # [step 7]
    byron_logging.debug("Individual: Fitness of %s/%s is %s", self, self.lineage, value)
```

## `macros`

Property: the macro instances (`NODE_ZERO` included), in genome order, which is not reliable.

## `frames`

Property: the frame instances, in genome order.

## `parameters`

Property: all the parameter instances of the nodes, in genome order.

## `syntactic_tree`

Property: the syntactic tree (only `SYNTAX` edges), after asserting that it is an arborescence.

## `select`

Yields the [`NodeView`](../node_view/NodeView.md) of the nodes that pass the filters, which are the keyword arguments of [`select_nodes`](../../tools/selector/select_nodes.md) (`src/byron/tools/selector.py`).

```python
def select(self, **filters) -> Iterator[NodeView]:
    G = self._genome
    return (NodeView(NodeReference(G, n)) for n in select_nodes(G, **filters))
```

## `to_json`

Returns the individual as JSON-able data: id, signature, fitness, age, lineage (operator name and the ids of the parents, those still alive), and the nodes. Each node names its element by its number in the signature of the grammar (`'zero'` for `NODE_ZERO`), its children and its parameters, and, for an alternative of macros, its form (`form_path`); the order of all of them is kept, as the operators draw from lists in that order. Raises [`SerializationError`](../jsonable/SerializationError.md) if an element is not reachable from the top frame.

### Pseudocode

```text
numbers ← {id(element): index in signature(top_frame)}       # [1]
for node n of G:                                             # [2]
    element number ← 'zero' | numbers[...] | raise SerializationError   # [2]
    record id, element, children (successors), form, parameters   # [3]
parents ← ids of the parents alive                           # [4]
return {id, signature, fitness, age, lineage, nodes}         # [5]
```

### Implementation

```python
def to_json(self) -> dict:
    from byron.grammar.signature import signature

    G = self._genome
    # [step 1]
    numbers = {id(e): i for i, e in enumerate(signature(self.top_frame).elements)}
    nodes = list()
    # [step 2]
    for n in G:
        element = type(G.nodes[n]['_selement'])
        if element is MacroZero:
            number = 'zero'
        elif id(element) in numbers:
            number = numbers[id(element)]
        else:
            raise SerializationError(...)
        # [step 3]
        node = {'id': int(n), 'element': number, 'children': [int(c) for c in get_successors(NodeReference(G, n))]}
        if isinstance(G.nodes[n]['_selement'], MacroAlternative):
            node['form'] = G.nodes[n]['_selement'].form_path
        parameters = {k: p.to_json() for k, p in G.nodes[n].items() if isinstance(p, ParameterABC)}
        if parameters:
            node['parameters'] = parameters
        nodes.append(node)
    # [step 4]
    parents = list()
    for parent in self._lineage.parents if self._lineage else ():
        try:
            parents.append(parent.id)
        except ReferenceError:
            pass  # the parent is gone
    operator = operator_key(self._lineage.operator) if self._lineage and self._lineage.operator else None
    # [step 5]
    return {
        'id': self._id,
        'signature': self.signature,
        'fitness': None if self._fitness is None else self._fitness.to_json(),
        'age': self._age.to_json(),
        'lineage': {'operator': operator, 'parents': parents},
        'nodes': nodes,
    }
```

## `from_json`

Rebuilds the genome of a new individual (only `NODE_ZERO`) from the data of `to_json`, with the elements of the current grammar. The lineage keeps the operator but not the parents, which only a population can find. Raises [`SerializationError`](../jsonable/SerializationError.md) if an element, a node, a child or a parameter is missing, or if the form of an alternative of macros is not valid. The individual rebuilt is finalized.

### Pseudocode

```text
assert the genome holds only NODE_ZERO                        # [1]
elements ← signature(top_frame).elements                      # [1]
for each saved node (not zero):                               # [2]
    element ← elements[number]; must be a macro or a frame    # [2]
    add the node with a new element instance, in its saved form   # [2]
    for each declared parameter (no saved value: raise):      # [3]
        create it; bind shared ones;                          # [3]
        defer structural ones and alternatives, load the others   # [3]
add SYNTAX edges for the saved children (missing: raise)   # [4]
fasten the subtree parameters                                 # [5]
load the deferred parameters                                  # [5]
id, fitness, age ← saved                                      # [6]
lineage ← Lineage(operator found by its key, ())              # [7]
```

### Implementation

```python
def from_json(self, data: dict) -> None:
    # NOTE[GX]: elements are matched by number in the signature (13-dec-2026)
    ...  # imports of fitness_from_json, signature, match_operators, get_operators
    # [step 1]
    assert list(self._genome) == [NODE_ZERO], f"{PARANOIA_VALUE_ERROR}: Can't deserialize into a non-empty genome"
    G = self._genome
    elements = signature(self.top_frame).elements
    structural = list()
    # [step 2]
    for d in data['nodes']:
        if d['element'] == 'zero':
            continue
        if not isinstance(d['element'], int) or not 0 <= d['element'] < len(elements):
            raise SerializationError(f"element #{d['element']} is not in the current grammar")
        element = elements[d['element']]
        if not issubclass(element, (Macro, FrameABC)):
            raise SerializationError(f"element #{d['element']} is not a macro nor a frame")
        node = Node(d['id'])
        selement = element()
        if isinstance(selement, MacroAlternative):
            try:
                selement.form_path = d['form']
            except (KeyError, IndexError, TypeError, ValueError) as problem:
                raise SerializationError(f"node {d['id']} has an invalid form: {problem!r}") from problem
        G.add_node(node, _type=MACRO if issubclass(element, Macro) else FRAME, _selement=selement)
        # [step 3]
        saved = d.get('parameters', dict())
        # from the instance: the parameters of an alternative are those of
        # its form
        for name, parameter_type in getattr(selement, 'PARAMETERS', dict()).items():
            if name not in saved:
                raise SerializationError(f"node {d['id']} has no value for parameter {name!r}")
            G.nodes[node][name] = parameter_type()
            if issubclass(parameter_type, ParameterSharedABC):
                G.nodes[node][name].bind(G)
            # NOTE[GX]: the form of an alternative may be a reference
            # (25-dec-2026)
            if issubclass(parameter_type, (ParameterStructuralABC, ParameterAlternative)):
                structural.append((G.nodes[node][name], saved[name]))
            else:
                G.nodes[node][name].from_json(saved[name])
    # [step 4]
    for d in data['nodes']:
        for child in d['children']:
            if Node(child) not in G:
                raise SerializationError(f"node {d['id']} has a missing child {child}")
            G.add_edge(Node(d['id']), Node(child), _type=SYNTAX)
    # [step 5]
    # references need their own node, fastened, and their targets in place
    fasten_subtree_parameters(NodeReference(G, NODE_ZERO))
    for parameter, saved in structural:
        parameter.from_json(saved)
    # [step 6]
    self._id = data['id']
    self._fitness = fitness_from_json(data['fitness'])
    self._age = Age()
    self._age.from_json(data['age'])
    # [step 7]
    key = data['lineage']['operator']
    operator = match_operators([key], get_operators()).get(key)
    self._lineage = Lineage(operator, ())
    self.finalize()
```

## `finalize`

Marks the genotype as final. The [`@genetic_operator`](../../registry/genetic_operator.md) wrapper calls it for each offspring, a [`Population`](../population/Population.md) for each individual it receives, and `from_json` for the individual it rebuilds. In paranoia mode, the [`fingerprint`](#fingerprint) is cached at once, so that later changes are detected; under `-O`, at its first access. Finalizing again has no effect. To modify a finalized individual, modify its `clone`.

```python
def finalize(self) -> None:
    if not self._finalized:
        self._finalized = True
        self._fingerprint = self._compute_fingerprint() if __debug__ else None
```

## `aging`

Increases the apparent age of the individual by `step` generations.

```python
def aging(self, step: int = 1) -> None:
    self.age += step
```

## `run_paranoia_checks`

Checks the consistency of the individual with `assert`s (they vanish under `-O`), and returns `True`. The checks are in groups: the structure of the genome (nodes are [`Node`](../node/Node.md)s, the graph is weakly connected also without `NODE_ZERO`, the syntactic tree is a tree spanning all the nodes); an individual with a fitness must be finalized; the edges (every edge has a `_type`, a `SYNTAX` edge has no other attribute, no duplicates, key 0; a `LINK` edge has an integer key of at least 1, so the two never collide); the nodes (each has an `_selement` of the kind of its `_type`, node 0 is a [`MacroZero`](../readymade_macros/MacroZero.md)); and the structural parameters (each has exactly one outgoing edge with its key, no `LINK` edge has an unknown key, each parameter is fastened to its own node, in the genome of this very individual and not in a copy or in another individual, keys are unique, and edges and parameters correspond one to one; the references that are the form of an alternative count too); last, the genotype of a finalized individual has not changed.

### Implementation

The code is a long run of `assert`s; the ones of each group are shown in short.

```python
def run_paranoia_checks(self) -> bool:
    # ==[check genome (structural)]==
    assert all(isinstance(n, Node) for n in self._genome.nodes), (...)
    assert nx.is_weakly_connected(self._genome), (...)
    G = nx.MultiDiGraph()
    G.add_edges_from(self.G.edges)
    G.remove_node(NODE_ZERO)
    assert sum(1 for _ in nx.weakly_connected_components(G)) == 1, (...)
    assert nx.is_branching(self.syntactic_tree) and nx.is_weakly_connected(self.syntactic_tree), (...)
    assert set(self.genome.nodes) == set(self.syntactic_tree.nodes), (...)
    # ==[check genome (fitness)]==
    assert self.finalized or not self.has_fitness, (...)
    # ==[check edges (semantic)]==
    edges = self._genome.edges(keys=True, data=True)
    assert all('_type' in d for u, v, k, d in edges), (...)
    assert all(d['_type'] != SYNTAX or len(d) == 1 for u, v, k, d in edges), (...)
    tree_edges = [(u, v) for u, v, k, d in edges if d['_type'] == SYNTAX]
    assert len(tree_edges) == len(set(tree_edges)), (...)
    # NOTE[GX]: the key of a SYNTAX edge is 0, the first key networkx
    # gives; the keys of the LINK edges are parameter ids, which start at 1,
    # so they never collide with it (20-dec-2026)
    assert all(k == 0 for u, v, k, d in edges if d['_type'] == SYNTAX), (...)
    assert all(isinstance(k, int) and k >= 1 for u, v, k, d in edges if d['_type'] == LINK), (...)
    # ==[check nodes (semantic)]==
    assert all('_selement' in d for n, d in self._genome.nodes(data=True)), (...)
    assert all(... isinstance(d['_selement'], Macro) and d['_type'] == 'macro' or ... FrameABC ... 'frame' ...), (...)
    assert isinstance(self._genome.nodes[0]['_selement'], MacroZero), (...)
    # ==[check structural parameter]==
    for node in (n for n, t in self._genome.nodes(data='_type') if t == MACRO):
        ...  # one outgoing edge per structural parameter, with its key; no LINK edge with an unknown key
    # graphs compare by identity: a copy of the genome is another genome
    assert all(fastened._node_reference == NodeReference(self._genome, n) ...), (...)
    ...  # keys of the structural edges are unique and match those of the structural parameters
    return self._check_unchanged()
```

## `describe`

Returns a one-line description of the individual: its id, and, as selected by the `include_*` flags, the fitness, a summary of the structure (frames, macros, parameters, structural links), the age and the lineage. With `max_recursion` above 0 (or `None`, unlimited) it also describes the parents, indented, skipping those that are gone. An individual without lineage has no parents to describe.

### Pseudocode

```text
desc ← id (bold if finalized)                                  # [1]
delem ← selected: fitness, structure summary, age, lineage     # [2]
descr ← indent + desc + ' ⇨ ' + join(delem, ' / ')            # [3]
if recursion left: for each parent: descr += '\n' + parent.describe(...)   # [4]
return descr                                                   # [5]
```

### Known bugs

- **L37** (Low): with `include_fitness` (the default) it reads the property `fitness`, which asserts that it is set, so in paranoia mode an individual without a fitness cannot be described.

### Implementation

```python
def describe(
    self,
    *,
    include_fitness=True,
    include_structure=True,
    include_age=True,
    include_lineage=True,
    max_recursion=0,
    _indent_level='',
):
    # [step 1]
    # NOTE[GX]: fix, str(self) already holds fitness and age (23-dec-2026)
    desc = f"{'𝐢' if self.finalized else '𝕚'}{self._id}"
    # [step 2]
    delem = list()
    if include_fitness:
        delem.append(f"fitness: {self.fitness}")
    if include_structure:
        node_types = list(t for n, t in self.G.nodes(data='_type'))
        n_nodes = len(self.G)
        n_macros = node_types.count(MACRO) - 1
        n_frames = node_types.count(FRAME)
        n_links = sum(True for _, _, k in self.G.edges(data='_type') if k != SYNTAX)
        n_params = sum(
            True
            for p in chain.from_iterable(
                self.G.nodes[n]['_selement'].parameter_types.items()
                for n in self.G
                if self.G.nodes[n]['_type'] == MACRO
            )
        )
        delem.append(
            f"{n_frames} frame(s) and {n_macros} macro(s) ({n_params:,} parameter(s) total, {n_links:,} structural)"
        )
    if include_age:
        delem.append(str(self.age))
    if include_lineage:
        delem.append(str(self.lineage))
    # [step 3]
    descr = f"""{_indent_level}{desc} ⇨ {' / '.join(delem)}"""
    # [step 4]
    if max_recursion is None or max_recursion > 0:
        if max_recursion is not None:
            max_recursion -= 1
        # NOTE[GX]: an individual built directly has no lineage (19-dec-2026)
        for p in self.lineage.parents if self.lineage else ():
            try:
                descr += '\n' + p.describe(..., max_recursion=max_recursion, _indent_level=_indent_level + '  ')
            except ReferenceError:
                pass
    # [step 5]
    return descr
```

## `discard_useless_components`

Removes the nodes that the body of the individual does not reach. The body is the first tree under `NODE_ZERO`; following `SYNTAX` and `LINK` edges forward, reaching a node keeps the whole tree under `NODE_ZERO` that holds it (e.g., a subroutine reached through a reference to its first macro, or the tree of a frame parameter). A tree that only references a kept tree is not kept. Asserts that the individual is not finalized.

### Pseudocode

```text
tree ← syntactic tree; roots[n] ← the root under NODE_ZERO of the tree holding n   # [1]
reached ← {NODE_ZERO}; stack ← [first child of NODE_ZERO]                         # [2]
while stack:                                                                       # [3]
    nodes ← DFS of the popped tree; reached ∪= nodes                               # [3]
    push the sorted roots of the trees pointed by out-edges of nodes, not reached  # [4]
remove the nodes not in reached                                                    # [5]
```

### Implementation

```python
def discard_useless_components(self) -> None:
    assert self._check_not_finalized("discard the useless components")
    G = self._genome
    # [step 1]
    tree = get_syntactic_tree(G)
    roots = {n: r for r in tree.successors(NODE_ZERO) for n in nx.dfs_preorder_nodes(tree, r)}
    # [step 2]
    reached = {NODE_ZERO}
    stack = [next(v for _, v in G.edges(NODE_ZERO))]
    # [step 3]
    while stack:
        nodes = set(nx.dfs_preorder_nodes(tree, stack.pop()))
        reached |= nodes
        # [step 4]
        # NOTE[GX]: fix, the roots were pushed in set order (18-dec-2026)
        stack.extend(sorted({roots[v] for u in nodes for _, v in G.out_edges(u) if v in roots} - reached))
    # [step 5]
    remove_nodes(G, [n for n in G if n not in reached])
```

## `create_phenotype`

Returns the text of the program, built at every call and never cached (see [`phenotype`](#phenotype)); it works on any individual, finalized or not. By default, the nodes are numbered in the order of the phenotype, as in [`canonic_representation`](#canonic_representation), and the genome is not modified; with `real_nodes=True`, the nodes are named after their ids in the genome. Until 26-Dec-2026 the method was `dump`, and always wrote the ids of the genome.

The extra parameters are the defaults, `DEFAULT_OPTIONS`, and the given ones, which override them; `$stripped` adds `STRIPPED_PARAMETERS`. The tree of a frame parameter is written inside its macro, not on its own; an element with a `FORCED_PARENT` is moved under the node of that frame. Node 0 (the header) is skipped unless `$dump_header` is true in the extra parameters at the top frame. Before the text is written, the parameters numbered at dump, such as the counters, get their numbers, from 1 at every call ([`_number_counters`](#_number_counters)); with `real_nodes=True`, the numbers are stored in the genome of the individual.

### Pseudocode

```text
if not real_nodes: return the text of the canonic representation, with its nodes   # [1]
extra ← defaults | options | given; if $stripped: extra |= STRIPPED   # [2]
tree ← copy of the syntactic tree                                    # [3]
packed ← roots of the trees of frame parameters; detach them         # [3]
move the children of NODE_ZERO with FORCED_PARENT under the first    # [4]
    node of that frame                                               # [4]
frame_list ← flatten the tree from NODE_ZERO, depth first            # [5]
if not $dump_header at the top frame: drop NODE_ZERO                 # [6]
_number_counters(G, tree, frame_list, 1, 2, 3, …)                    # [7]
return _dump_frame_list(frame_list, tree, extra, packed)             # [8]
```

### Implementation

```python
def create_phenotype(self, extra_parameters=None, *, real_nodes=False) -> str:
    # [step 1]
    if not real_nodes:
        canonic = self.canonic_representation
        return canonic.create_phenotype(extra_parameters, real_nodes=True)
    # [step 2]
    # NOTE[GX]: fix, a partial dict replaced the defaults and the dump raised
    # KeyError (16-dec-2026)
    extra_parameters = DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | (extra_parameters or dict())
    if extra_parameters['$stripped']:
        extra_parameters |= STRIPPED_PARAMETERS
    # [step 3]
    tree = get_syntactic_tree(self._genome).copy()
    packed = Individual._packed_roots(self._genome)
    tree.remove_edges_from(list(tree.in_edges(packed)))
    # [step 4]
    for node in list(v for _, v in tree.edges(NODE_ZERO) if self.genome.nodes[v]['_selement'].FORCED_PARENT):
        target = self.genome.nodes[node]['_selement'].FORCED_PARENT
        tree.remove_edge(NODE_ZERO, node)
        parent = next(n for n, f in self.genome.nodes(data='_selement') if f.__class__ == target)
        tree.add_edge(parent, node)
    # [step 5]
    frame_list = Individual._recursive_flatten_frames(
        NodeReference(self.genome, NODE_ZERO), tree, extra_parameters, tuple(), list()
    )
    # [step 6]
    # NOTE[GX]: the top frame may declare $stripped or $dump_header too
    # (16-dec-2026)
    top_path = frame_list[1][1] if len(frame_list) > 1 else frame_list[0][1]
    if not Individual._path_parameters(extra_parameters, top_path)['$dump_header']:
        # node 0 holds the header, a MacroZero; skipping the node also skips the text after it
        frame_list = [(nr, path) for nr, path in frame_list if nr.node != NODE_ZERO]
    # [step 7]
    Individual._number_counters(self._genome, tree, frame_list, count(1))
    # [step 8]
    return Individual._dump_frame_list(frame_list, tree, extra_parameters, packed)
```

### Known bugs

- **L30** (Low): without `real_nodes`, every call clones and relabels the individual.

## `_number_counters`

Static method: stores the numbers of the parameters numbered at dump, taken from `numbers` in the order of the phenotype: node by node as in the flattened list, within a macro in the order of the placeholders in its text (the genome stores the parameters by name), and the tree of a frame parameter where its placeholder is. The numbers are all assigned before any text is written, so a macro may show the values of a later one.

### Pseudocode

```text
for node in frame_list:                                          # [1]
    names ← parameters, sorted by the position of {name in text  # [2]
    for p in parameters in that order:                           # [3]
        if p is a frame parameter: recurse on its tree           # [4]
        elif p is numbered at dump: p.value ← next number        # [5]
```

### Implementation

{% raw %}
```python
@staticmethod
def _number_counters(G: nx.MultiDiGraph, tree: nx.DiGraph, frame_list: list, numbers: Iterator[int]) -> None:
    for (nr, _) in frame_list:
        data = G.nodes[nr.node]
        names = [k for (k, p) in data.items() if isinstance(p, ParameterABC)]
        if len(names) > 1:
            text = data['_selement'].text
            start = {k: m.start() if (m := re.search(f'\\{{{k}\\b', text)) else len(text) for k in names}
            names.sort(key=start.__getitem__)
        for name in names:
            parameter = data[name]
            if isinstance(parameter, ParameterFrameABC):
                if parameter.value is not None:
                    root = NodeReference(G, parameter.value)
                    packed_list = Individual._recursive_flatten_frames(root, tree, dict(), tuple(), list())
                    Individual._number_counters(G, tree, packed_list, numbers)
            elif parameter.is_numbered_at_dump:
                parameter.value = next(numbers)
```
{% endraw %}

## `_dump_frame_list`

Static method: writes the text of a flattened list of `(NodeReference, path)` pairs, in the order of the phenotype. For each node it merges the extra parameters along the path, the node's own parameters, and the text of the packed trees of its frame parameters; adds the separator of the parent bunch before every child but the first; and writes `_text_before_node`, the label if the node has more than one incoming edge (never for the root of a packed tree), the macro or frame text (a macro's `dump`, a frame comment if `$dump_node_info`), and `_text_after_node`. A frame with a `STRIP`, i.e., a [`bnf`](../../grammar/bnf/bnf.md), writes its whole subtree at once with `_dump_tree`, followed by `_text_after_macro` unless `STRIP` is a callable, and its descendants are skipped; the frames of the classes in `plain` ignore their `STRIP`. The label and all the `_text_*` values are format strings, filled with the same values as the text of a macro. Nodes with `$omit_from_dump` write nothing.

### Pseudocode

```text
bunch_children ← for each parent with SEPARATOR: its children, in order    # [1]
for (nr, path) in frame_list:                                              # [2]
    local ← extra of the path | node info | packed trees of frame params   # [3]
    if nr is a bunch child, not the first: phenotype += SEPARATOR          # [4]
    bag ← ValueBag(local)                                                  # [5]
    node_str ← before_node, label if shared, macro or frame text, after_node   # [5]
    if frame has STRIP, not plain: node_str += _dump_tree; skip its subtree    # [6]
    if not $omit_from_dump: phenotype += node_str                          # [7]
return phenotype                                                           # [8]
```

### Known bugs

- **L38** (Low): the separator is added before `$omit_from_dump` is tested, so an omitted child of a bunch still writes its separator, and if the first child is omitted the text starts with a separator.

### Implementation

```python
@staticmethod
def _dump_frame_list(frame_list, tree, extra_parameters, packed, plain=()) -> str:
    # [step 1]
    # map the bunch parents to their children, for the separator
    bunch_children: dict[int, list[int]] = {}
    for nr, path in frame_list:
        if len(path) >= 2:
            parent_selement = path[-2]
            if hasattr(parent_selement, 'SEPARATOR') and parent_selement.SEPARATOR is not None:
                parent_node = None
                for edge in tree.in_edges(nr.node):
                    parent_node = edge[0]
                    break
                if parent_node is not None:
                    bunch_children.setdefault(parent_node, []).append(nr.node)
    phenotype = ''
    stripped_depth = None  # the depth of the stripped frame just written
    # [step 2]
    for nr, path in frame_list:
        # the subtree of a stripped frame is already written
        if stripped_depth is not None and len(path) > stripped_depth:
            continue
        stripped_depth = None
        # [step 3]
        # a frame parameter writes its packed tree (NOTE[GX], 17-dec-2026)
        local_parameters = Individual._path_parameters(extra_parameters, path)
        local_parameters |= {'_node': NodeView(nr)}
        local_parameters |= {'_byron': Individual.BYRON}
        local_parameters |= nr.graph.nodes[nr.node]
        local_parameters |= {
            k: Individual._dump_packed(
                nr.graph, tree, p, Individual._path_parameters(extra_parameters, path[:-1]), packed
            )
            for k, p in nr.graph.nodes[nr.node].items()
            if isinstance(p, ParameterFrameABC)
        }
        # [step 4]
        # separator for bunch children
        if len(path) >= 2:
            parent_selement = path[-2]
            if hasattr(parent_selement, 'SEPARATOR') and parent_selement.SEPARATOR is not None:
                ...  # find the parent node; if this is not its first child:
                phenotype += parent_selement.SEPARATOR
        # [step 5]
        bag = ValueBag(local_parameters)
        # NOTE[GX]: fix L17, the texts around the elements were written
        # literally, only the label was formatted (26-dec-2026)
        node_str = bag['_text_before_node'].format(**bag)
        if nr.graph.in_degree(nr.node) > 1 and nr.node not in packed:
            node_str += bag['_label'].format(**bag)
        if nr.graph.nodes[nr.node]['_type'] == MACRO:
            node_str += bag['_text_before_macro'].format(**bag)
            node_str += nr.graph.nodes[nr.node]['_selement'].dump(bag)
            if bag['$dump_node_info'] and nr.node != NODE_ZERO:
                if node_str:
                    node_str += '  '
                node_str += '{_comment} 🖋 {_node.path_string} ➜ {_node.type_}'.format(**bag)
            node_str += bag['_text_after_macro'].format(**bag)
        elif nr.graph.nodes[nr.node]['_type'] == FRAME:
            node_str += bag['_text_before_frame'].format(**bag)
            if bag['$dump_node_info']:
                node_str += '{_comment} 🖋 {_node.path_string} ➜ {_node.type_}'.format(**bag)
                node_str += bag['_text_after_macro'].format(**bag)
            node_str += bag['_text_after_frame'].format(**bag)
        node_str += bag['_text_after_node'].format(**bag)
        # [step 6]
        selement = path[-1]
        strip = getattr(selement, 'STRIP', None)
        if strip is not None and not isinstance(selement, plain):
            stripped_depth = len(path)
            node_str += Individual._dump_tree(
                nr,
                tree,
                strip,
                Individual._path_parameters(extra_parameters, path[:-1]),
                packed | {nr.node},  # the label is written above
                plain + (type(selement),),
            )
            if not callable(strip):
                node_str += bag['_text_after_macro'].format(**bag)
        # [step 7]
        if not bag['$omit_from_dump']:
            phenotype += node_str
    # [step 8]
    return phenotype
```

## `_dump_packed`

Static method: writes the text of the tree of a frame parameter, starting from `context` (the extra parameters of the frames around the macro), and processed as its `STRIP` tells; see `_dump_tree`.

### Implementation

```python
@staticmethod
def _dump_packed(
    G: nx.MultiDiGraph,
    tree: nx.DiGraph,
    parameter: ParameterFrameABC,
    context: dict,
    packed: set,
) -> str:
    return Individual._dump_tree(NodeReference(G, parameter.value), tree, parameter.STRIP, context, packed, ())
```

## `_dump_tree`

Static method: writes the text of the tree below `root`, of a frame parameter or of a [`bnf`](../../grammar/bnf/bnf.md), processed by `strip`. The text starts from `context`, the extra parameters of the elements around the tree. If `strip` is `' '`, `''` or `'sympy'`, `$stripped` is forced over them, and the macros are followed by the separator, a space for `'sympy'`; the elements of the tree may still set their own extra parameters. A space and `'sympy'` also reduce every run of whitespace to one space; then the text is simplified by SymPy, or passed to the callable `strip`.

`plain` holds the classes of the frames that ignore their own `STRIP`. A `bnf` adds itself, so only its outermost instance is processed. Under `'sympy'` no frame is processed on its own, as the terms of a subtree may change order: `x * z + y` is not `x * y + z`. Under `''`, the frames that would join their tokens with a space do not. A different rule still applies its own `STRIP` in the other cases, e.g., a `'sympy'` expression in a statement on one line.

### Pseudocode

```text
if strip is a string: context += $stripped, _text_after_macro ← separator   # [1]
if 'sympy': all frames are plain; if '': those with STRIP ' ' are too        # [2]
text ← _dump_frame_list(flattened tree)                                     # [3]
if ' ' or 'sympy': reduce the whitespace to single spaces                   # [4]
if 'sympy': simplify; if callable: text ← strip(text)                       # [5]
return text
```

### Implementation

```python
@staticmethod
def _dump_tree(
    root: NodeReference,
    tree: nx.DiGraph,
    strip: str | Callable[[str], str] | None,
    context: dict,
    packed: set,
    plain: tuple[type[FrameABC], ...],
) -> str:
    # NOTE[GX]: shared by the frame parameters and by the `bnf` rules, and
    # the separator is a space by default (26-dec-2026)
    parameters = copy(context)
    if isinstance(strip, str):
        separator = ' ' if strip == 'sympy' else strip
        parameters |= {'$stripped': True} | STRIPPED_PARAMETERS | {'_text_after_macro': separator}
    frame_list = Individual._recursive_flatten_frames(root, tree, parameters, tuple(), list())
    if strip == 'sympy':
        plain = (FrameABC,)
    elif strip == '':
        plain += tuple({type(path[-1]) for _, path in frame_list if getattr(path[-1], 'STRIP', None) == ' '})
    text = Individual._dump_frame_list(frame_list, tree, parameters, packed, plain)
    if strip in (' ', 'sympy'):
        text = ' '.join(text.split())
    if strip == 'sympy':
        text = Individual._simplify_with_sympy(text)
    elif callable(strip):
        text = strip(text)
    return text
```

## `_simplify_with_sympy`

Static method: simplifies the text of a packed tree as an expression with SymPy's `parse_expr`. Every name of the text becomes a symbol, so SymPy's own names (`I`, `E`, `S`, `N`) keep the meaning of the grammar, and `^` is a power, not an exclusive or. If the text is not an expression, a user warning is issued and the text is returned as it is. SymPy evaluates constant arithmetic exactly, so huge constant powers such as `9**8**9` may take very long.

### Implementation

```python
@staticmethod
def _simplify_with_sympy(text: str) -> str:
    import io, keyword, tokenize
    from sympy import Symbol
    from sympy.parsing.sympy_parser import convert_xor, parse_expr, standard_transformations

    try:
        tokens = tokenize.generate_tokens(io.StringIO(text).readline)
        names = {t.string for t in tokens if t.type == tokenize.NAME and not keyword.iskeyword(t.string)}
        local_dict = {name: Symbol(name) for name in names}
        parsed = parse_expr(text, local_dict=local_dict, transformations=standard_transformations + (convert_xor,))
        return str(parsed)
    except Exception as error:  # SymPy and tokenize raise many kinds of errors
        user_warning(
            f"SymPy can't simplify the text {text!r}: {error} — the tree is not simplified", stacklevel_offset=1
        )
        return text
```

## `_packed_roots`

Static method: the set of the roots of the trees that frame parameters write inside macros.

```python
@staticmethod
def _packed_roots(G) -> set:
    return {p.value for _, p in get_node_parameters(G) if isinstance(p, ParameterFrameABC)} - {None}
```

## `_path_parameters`

Static method: merges the extra parameters of the elements along a path, later elements winning. An element that declares `$stripped` forces `STRIPPED_PARAMETERS` before its own extra parameters, so values that it, or a later element, sets explicitly still win.

```python
@staticmethod
def _path_parameters(extra_parameters, path) -> dict:
    parameters = copy(extra_parameters)
    for element in path:
        if element.EXTRA_PARAMETERS.get('$stripped'):
            parameters |= STRIPPED_PARAMETERS
        parameters |= element.EXTRA_PARAMETERS
    return parameters
```

## `_recursive_flatten_frames`

Static method: flattens the tree below a node into a list of `(NodeReference, path)` pairs, depth first, where `path` is the tuple of the elements from the top to the node. Appends to and returns `dump`.

```python
@staticmethod
def _recursive_flatten_frames(nr, T, extra_parameters, path, dump) -> list:
    local_parameters = copy(extra_parameters)
    local_parameters |= nr.graph.nodes[nr.node]['_selement'].EXTRA_PARAMETERS
    path = tuple(list(path) + [nr.graph.nodes[nr.node]['_selement']])
    dump.append((NodeReference(nr.graph, nr.node), path))
    for n in [v for u, v in T.out_edges(nr.node)]:
        Individual._recursive_flatten_frames(NodeReference(nr.graph, n), T, local_parameters, path, dump)
    return dump
```

## `_dump_node_recursive`

Static method: an older recursive writer of the text of a subtree. Nothing calls it except itself (`_dump_frame_list` replaced it), and it lacks the separators, the packed trees and `$omit_from_dump`; it is dead code.

```python
@staticmethod
def _dump_node_recursive(
    nr, T, extra_parameters, dump
) -> str: ...  # as the body of _dump_frame_list, for one node, then recurses on the children
```

### Known bugs

- **L35** (Low): dead code: nothing calls it except itself.

