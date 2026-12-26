###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################

# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.

# =[ HISTORY ]===============================================================
# v1 / August 2023 / Squillero (GX)
# v1.1 / December 2026 / Claude Code (CC)

# NOTE[GX]: This file contains code that some programmer may find upsetting

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['Age', 'Brood', 'Individual', 'Lineage']

import re
import sys
from collections import Counter
from collections.abc import Callable, Iterator
from copy import copy, deepcopy
from dataclasses import dataclass
from itertools import chain, count
from typing import Any, Self

import networkx as nx

from byron import logging as byron_logging
from byron.classes.byron import Byron
from byron.classes.fitness import FitnessABC
from byron.classes.frame import FrameABC
from byron.classes.ids import IDS
from byron.classes.jsonable import Jsonable, SerializationError
from byron.classes.macro import Macro, MacroAlternative
from byron.classes.node import NODE_ZERO, Node
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.classes.parameter import (
    ParameterABC,
    ParameterAlternative,
    ParameterFrameABC,
    ParameterSharedABC,
    ParameterStructuralABC,
)
from byron.classes.paranoid import Paranoid
from byron.classes.readymade_macros import MacroZero
from byron.classes.value_bag import ValueBag
from byron.global_symbols import (
    ATTRIBUTE_PROVIDERS,
    ATTRIBUTE_SIGNATURE,
    DEFAULT_EXTRA_PARAMETERS,
    DEFAULT_OPTIONS,
    FRAME,
    LINK,
    MACRO,
    PARANOIA_TYPE_ERROR,
    PARANOIA_VALUE_ERROR,
    STRIPPED_PARAMETERS,
    SYNTAX,
)
from byron.tools.graph import (
    fasten_subtree_parameters,
    get_node_parameters,
    get_successors,
    get_syntactic_tree,
    remove_nodes,
)
from byron.tools.selector import select_nodes
from byron.user_messages import check_valid_types, user_warning


@dataclass(slots=True)
class Brood:
    """The offspring of one call of a genetic operator, as their fitness comes.

    The offspring of a call share one brood, so that the call counts at most
    one success, when an offspring is better than all its parents, and one
    failure, when all the offspring are worse than all the parents (see the
    setter of `Individual.fitness`).
    """

    size: int
    evaluated: int = 0
    succeeded: bool = False
    all_worse: bool = True


@dataclass(frozen=True, slots=True)
class Lineage:
    """The ancestry of an individual.

    Attributes
    ----------
    operator
        The genetic operator that generated the individual.
    parents
        The parents of the individual.
    brood
        The brood the individual was drawn from, if any.
    """

    operator: Callable | None
    parents: tuple
    brood: Brood | None = None

    def __str__(self) -> str:
        parents = list()
        for p in self.parents:
            try:
                parents.append(str(p))
            except ReferenceError:
                # ☠ ⚰ (coffin) ⚱ (urn) 💀 ✝
                parents.append("☠")

        name = self.operator.__name__ if self.operator is not None else "None"
        return name + "(" + ", ".join(parents) + ")"


@dataclass(slots=True)
class Age(Jsonable):
    """The age of an individual.

    Attributes
    ----------
    birth
        The generation of birth, `None` if not yet set.
    apparent_age
        The age, as perceived by the evolution.
    """

    birth: int | None = None
    apparent_age: int = 0

    def to_json(self) -> dict:
        """The age, as JSON-able data."""
        return {'birth': self.birth, 'apparent_age': self.apparent_age}

    def from_json(self, data: dict) -> None:
        """Restores the age from JSON-able data."""
        self.birth, self.apparent_age = data['birth'], data['apparent_age']

    def __iadd__(self, generations: int) -> Self:
        self.apparent_age += generations
        return self

    def __str__(self) -> str:
        return f'⚝{self.birth}' + (f' (⌛ {self.apparent_age})' if self.apparent_age else '')


class Individual(Paranoid, Jsonable):
    """
    An individual, that is, a genotype and its fitness

    An Individual is a forest stored in a NetworkX MultiDiGraph, each tree
    representing a chunk of code, plus the grammar, i.e., the rules, to check
    its structural correctness.

    All tree root nodes are connected to "Node Zero" -- thus, technically, it is
    not a forest, but a single tree :$

    Edges of `_type=SYNTAX` form the syntactic tree; edges of `_type=LINK`
    store parameters and other references -- thus, technically, the individual
    is not even a tree, but a weakly-connected multigraph that may contain loops
    ://)

    Individuals are created by passing a reference to the top frame. Please note
    that frames are types, and their instances (i.e., the objects) are stored as
    attributes inside the tree nodes.

    Individuals are managed by a `Population` class.

    An individual is *finalized* when its genotype is final, that is, when the
    genetic operator that created it returns it (see `finalize`): from then on
    its phenotype is cached, its fitness can be set, once, and its genome must
    not change. To modify an individual, modify its `clone`.
    """

    __slots__ = [
        '_genome',
        '_fitness',
        '_lineage',
        '_age',
        '_id',
        '_finalized',
        '_fingerprint',
        '_symbols',
        '_phenotype',
        '__weakref__',
    ]  # weakref: the lineage keeps proxies

    _genome: nx.classes.MultiDiGraph
    _fitness: FitnessABC | None
    _lineage: Lineage | None
    _age: Age
    _finalized: bool
    _fingerprint: tuple | None  # cached once finalized
    _symbols: Counter[int] | None  # cached once finalized
    _phenotype: tuple[dict, str] | None  # the parameters used, and the text

    BYRON: Byron = Byron()

    from ._individual_as import (
        _draw_forest,
        _draw_lgp,
        _lgp_columns,
        as_forest,
        as_lgp,
    )

    def __init__(self, top_frame: type[FrameABC], genome: nx.MultiDiGraph | None = None) -> None:
        self._id = IDS.next('individual')  # NOTE[GX]: see ids.py (17-dec-2026)
        if genome:
            self._genome = genome
        else:
            self._genome = nx.MultiDiGraph(top_frame=top_frame)
            self._genome.add_node(NODE_ZERO, _selement=MacroZero(), _type=MACRO)
            self._genome.graph[ATTRIBUTE_PROVIDERS] = set()
        if ATTRIBUTE_SIGNATURE not in self._genome.graph:
            from byron.grammar.signature import signature

            self._genome.graph[ATTRIBUTE_SIGNATURE] = signature(top_frame).digest
        self._fitness = None
        self._lineage = None
        self._age = Age()
        self._finalized = False
        self._fingerprint = None
        self._symbols = None
        self._phenotype = None

    # NOTE[GX]: fix L27, no `__del__`: it emptied the genome, even when the
    # caller, or a view of a node, was still using it. The genome is freed with
    # the individual, unless it is in use: at once, or by the garbage collector
    # if it has references, whose parameters refer to the genome that holds
    # them (26-dec-2026)

    def __str__(self) -> str:
        return f"{'𝐢' if self.finalized else '𝕚'}{self._id} ({self._fitness} / {self.age})"

    # NOTE[GX]: two individuals are equal if they have the same genotype, told
    # by the fingerprint; it was an isomorphism between the genomes, true only
    # for the same object, as the elements compare by id (26-dec-2026)
    # NOTE[GX]: the fitnesses are not compared, as a noisy fitness function may
    # give different values to the same genotype (26-dec-2026)
    # (Any: as in object.__eq__, any value is compared)
    def __eq__(self, other: Any) -> bool:
        if self is other:
            return True
        if not isinstance(other, Individual):
            return NotImplemented
        return self.fingerprint == other.fingerprint

    def __hash__(self) -> int:
        # the hash of a genotype that may still change is not stable
        assert self.finalized, (
            f"{PARANOIA_VALUE_ERROR}: can't hash {self}: expected a finalized individual"
            + " — call 'finalize()' or add it to a population"
        )
        return hash(self.fingerprint)

    # PROPERTIES

    @property
    def size(self) -> int:
        """The approximate memory used by the individual, in bytes.

        The sum of the shallow sizes (`sys.getsizeof`) of the object, of its
        lineage and fitness, of the nodes and edges of the genome, and of the
        values stored in the nodes: the syntactic elements and the
        parameters. Objects shared with other individuals, such as the
        classes of the grammar, are not counted.
        """
        s = sys.getsizeof(self) + sys.getsizeof(self._lineage) + sys.getsizeof(self._fitness)
        s += sum(sys.getsizeof(n) for n in self._genome.nodes) + sum(sys.getsizeof(e) for e in self._genome.edges)
        s += sum(sys.getsizeof(v) for _, data in self._genome.nodes(data=True) for v in data.values())
        return s

    @property
    def id(self) -> int:
        """The unique id of the individual."""
        return self._id

    @property
    def finalized(self) -> bool:
        """Tells whether the genotype is final (see `finalize`)."""
        # NOTE[GX]: it told whether the fitness was set, now `has_fitness`
        # (26-dec-2026)
        return self._finalized

    @property
    def has_fitness(self) -> bool:
        """Tells whether the individual has been evaluated."""
        return self._fitness is not None

    @property
    def phenotype(self) -> str:
        """The text of the program, with the standard parameters.

        See `create_phenotype`. The text is cached only if the individual is
        finalized, and rebuilt if the global parameters change.
        """
        # NOTE[GX]: created at the first access, not by `finalize`, as the
        # grammar may need extra parameters that only the population knows
        # (26-dec-2026)
        if not self._finalized:
            return self.create_phenotype()
        parameters = DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS
        if self._phenotype is None or self._phenotype[0] != parameters:
            self._phenotype = parameters, self.create_phenotype()
        return self._phenotype[1]

    @property
    def valid(self) -> bool:
        """Tells whether all nodes of the genome are valid."""
        return all(
            self.genome.nodes[n]['_selement'].is_valid(NodeView(NodeReference(self._genome, n))) for n in self._genome
        )

    @property
    def clone(self) -> Individual:
        """A copy of the individual, with a new id and no fitness.

        The copy is not finalized, so it can be modified.
        """
        scratch = self._fitness, self._lineage, self._fingerprint, self._symbols
        self._fitness, self._lineage, self._fingerprint, self._symbols = None, None, None, None
        new = deepcopy(self)
        new._id = IDS.next('individual')  # NOTE[GX]: see ids.py (17-dec-2026)
        self._fitness, self._lineage, self._fingerprint, self._symbols = scratch
        new._age = Age()
        new._lineage = Lineage(None, (self,))
        new._finalized, new._phenotype = False, None
        Node.reset_labels(new.genome)
        return new

    @property
    def canonic_representation(self) -> Individual:
        """A clone of the individual, with the genome in canonic form.

        The clone is finalized if the individual is: its genotype is the same.
        """
        new = self.clone
        new._genome = Node.relabel_to_canonic_form(new._genome)
        # the fingerprint does not depend on the ids of the nodes
        new._finalized, new._fingerprint = self._finalized, self._fingerprint
        return new

    @property
    def nodes(self) -> tuple[int, ...]:
        """Returns all node indexes in reliable order."""
        assert nx.is_arborescence(self.syntactic_tree), f"{PARANOIA_VALUE_ERROR}: Syntactic tree is not a tree!?"
        return tuple(select_nodes(self._genome, include_zero=True))

    @property
    def nx_nodes(self) -> nx.classes.reportviews.NodeView:
        """Mirror NetworkX's nodes"""
        return self._genome.nodes

    @property
    def top_frame(self) -> type[FrameABC]:
        """The top frame of the genome."""
        return self._genome.graph['top_frame']

    @property
    def signature(self) -> str:
        """The digest of the signature of the grammar of the individual."""
        return self._genome.graph[ATTRIBUTE_SIGNATURE]

    @property
    def G(self) -> nx.classes.MultiDiGraph:
        """Individual's underlying NetworkX MultiDiGraph."""
        # TODO DeprecationWarning?
        return self._genome

    @property
    def genome(self) -> nx.classes.MultiDiGraph:
        """Individual's genome (i.e., the underlying NetworkX MultiDiGraph)."""
        # TODO: Add paranoia check?
        return self._genome

    @genome.setter
    def genome(self, new_genome: nx.classes.MultiDiGraph) -> None:
        """Sets the individual's genome (i.e., the NetworkX MultiDiGraph)."""
        assert self._check_not_finalized("replace the genome")
        self._genome = new_genome

    @property
    def lineage(self) -> Lineage | None:
        """The lineage of the individual, `None` if it has none."""
        return self._lineage

    @property
    def fingerprint(self) -> tuple:
        """What the genome holds, regardless of the ids of its nodes.

        For each node, in preorder of the trees hung from node zero: the
        class of its element, the form it takes if it is an alternative of
        macros, its number of children, and its parameters, sorted by key, a
        plain value by its `repr` and a reference by the preorder position of
        its target. Two individuals with the same
        fingerprint encode the same program, so an operator whose offspring
        has the fingerprint of a parent made a no-op. It is what `==` compares,
        and it is cached only if the individual is finalized.
        """
        if not self._finalized:
            return self._compute_fingerprint()
        if self._fingerprint is None:
            self._fingerprint = self._compute_fingerprint()
        return self._fingerprint

    def _compute_fingerprint(self) -> tuple:
        """Builds the fingerprint from the genome, ignoring the cached one."""
        G = self._genome
        nodes = list(select_nodes(G, include_zero=True))
        position = {n: i for i, n in enumerate(nodes)}
        children = Counter(u for u, _, t in G.edges(data='_type') if t == SYNTAX)
        return tuple(self._node_fingerprint(n, children[n], position.get) for n in nodes)

    def _node_fingerprint(self, node: int, num_children: int, describe_target: Callable[[int], Any]) -> tuple:
        """Builds the entry of a node in the fingerprint.

        `describe_target` tells how to write the target of a reference: by its
        position in `fingerprint`, by the class of its element in `symbols`.
        """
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

    @property
    def symbols(self) -> Counter[int]:
        """The individual as a message: its symbols, and how many of each.

        Each node gives the hash of its full fingerprint, position included,
        and one symbol for each path that goes up from it: the node alone, the
        node and its parent, and so on up to node zero. In a path, the
        fingerprints hold no positions, neither of the node nor of the targets
        of its references, so code that is moved keeps some of its symbols.
        The symbols are hashes: they change from one process to another. The
        counter is cached if the individual is finalized: do not modify it.
        """
        if not self._finalized:
            return self._compute_symbols()
        if self._symbols is None:
            self._symbols = self._compute_symbols()
        return self._symbols

    def _compute_symbols(self) -> Counter[int]:
        """Builds the symbols from the genome, ignoring the cached ones."""
        # NOTE[GX]: fix M3, the symbols held the ids of the nodes, which are
        # unique, so not even two clones shared them (26-dec-2026)
        G = self._genome
        nodes = list(select_nodes(G, include_zero=True))
        syntax = [(u, v) for u, v, t in G.edges(data='_type') if t == SYNTAX]
        parent = {v: u for u, v in syntax}
        children = Counter(u for u, _ in syntax)
        type_ = {n: type(G.nodes[n]['_selement']) for n in nodes}

        symbols = Counter(hash(entry) for entry in enumerate(self.fingerprint))
        # the symbols of the paths from each node, the shortest first; a path
        # is the node and a path of its parent, which comes first in preorder,
        # so chaining the hashes avoids building the tuples
        paths: dict[int, list[int]] = dict()
        for node in nodes:
            fingerprint = self._node_fingerprint(node, children[node], type_.get)
            above = paths[parent[node]] if node in parent else []
            paths[node] = [hash((fingerprint,)), *(hash((fingerprint, path)) for path in above)]
            symbols.update(paths[node])
        return symbols

    @property
    def age(self) -> Age:
        """The age of the individual"""
        return self._age

    @age.setter
    def age(self, value: Age) -> None:
        """Sets the age of the individual."""
        assert value is not None, f"{PARANOIA_VALUE_ERROR}: invalid age: expected an Age, found None"
        self._age = value

    @property
    def fitness(self) -> FitnessABC:
        """The fitness of the individual."""
        assert self.has_fitness, f"{PARANOIA_VALUE_ERROR}: fitness not set: expected an evaluated individual"
        return self._fitness

    def _check_fitness(self, value: FitnessABC) -> bool:
        """Checks that `value` is a fitness, and that it can be set now."""
        check_valid_types(value, FitnessABC)
        assert self.finalized, (
            f"{PARANOIA_VALUE_ERROR}: can't set the fitness of {self}: expected a finalized individual"
            + " — call 'finalize()' or add it to a population"
        )
        assert not self.has_fitness, f"{PARANOIA_VALUE_ERROR}: fitness already set to {self._fitness}"
        return self._check_unchanged()

    def _check_unchanged(self) -> bool:
        """Checks that the genotype has not changed since it was finalized."""
        assert self._fingerprint is None or self._fingerprint == self._compute_fingerprint(), (
            f"{PARANOIA_VALUE_ERROR}: the genotype of {self} changed after it was finalized: expected no changes"
            + " — modify a clone"
        )
        return True

    def _check_not_finalized(self, action: str) -> bool:
        """Checks that the genotype can still be modified."""
        assert not self.finalized, (
            f"{PARANOIA_VALUE_ERROR}: can't {action} of {self}: expected an individual not finalized — modify a clone"
        )
        return True

    @fitness.setter
    def fitness(self, value: FitnessABC) -> None:
        """Sets the fitness of the individual and updates operator stats"""
        assert self._check_fitness(value)
        self._fitness = value
        if self._lineage is None or self._lineage.operator is None:
            byron_logging.debug("Individual: Fitness of %s is %s", self, value)
            return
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
        if parents and brood is not None:
            better = all(value >> f for f in parents)
            brood.all_worse &= all(value << f for f in parents)
            brood.evaluated += 1
            if better and not brood.succeeded:
                brood.succeeded = True
                self._lineage.operator.stats.successes += 1
            elif brood.evaluated == brood.size and brood.all_worse:
                self._lineage.operator.stats.failures += 1
        byron_logging.debug("Individual: Fitness of %s/%s is %s", self, self.lineage, value)

    #######################################################################
    # CACHED PROPERTIES

    @property
    def macros(self) -> list[Macro]:
        """Returns all macro instances in unreliable order."""
        G = self._genome
        return [G.nodes[n]['_selement'] for n in select_nodes(G, kind=MACRO, include_zero=True, order='genome')]

    @property
    def frames(self) -> list[FrameABC]:
        """Returns all frame instances in unreliable order."""
        G = self._genome
        return [G.nodes[n]['_selement'] for n in select_nodes(G, kind=FRAME, order='genome')]

    @property
    def parameters(self) -> list[ParameterABC]:
        """Returns all parameter instances in unreliable order."""
        G = self._genome
        return [
            p
            for n in select_nodes(G, parameter=ParameterABC, include_zero=True, order='genome')
            for p in G.nodes[n].values()
            if isinstance(p, ParameterABC)
        ]

    @property
    def syntactic_tree(self) -> nx.classes.DiGraph:
        """The individual's syntactic tree (only `kind=SYNTAX` edges)."""
        tree = get_syntactic_tree(self._genome)
        assert nx.is_arborescence(tree), f"{PARANOIA_VALUE_ERROR}: Syntactic tree is not a tree!?"
        return tree

    #######################################################################
    # PUBLIC METHODS

    def select(self, **filters: Any) -> Iterator[NodeView]:
        """Yields the views of the nodes of the genome that pass the filters.

        The filters are the keyword arguments of `select_nodes`
        (`src/byron/tools/selector.py`): `kind`, `element`, `typepath`,
        `within`, `parameter`, `min_children`, `max_children`, `growable`,
        `shrinkable`, `referenced`, `depth`, `where`, `include_zero` and
        `order`. A view gives the element (`selement`), its class (`type_`),
        the node, its path, TypePath and parameter values (`p`).

        Examples
        --------
        >>> [v.selement for v in individual.select(element=byron.C.Macro)]
        >>> individual.select(typepath=('Body',), referenced=True)
        """
        G = self._genome
        return (NodeView(NodeReference(G, n)) for n in select_nodes(G, **filters))

    def to_json(self) -> dict:
        """The individual, as JSON-able data.

        Each node names its element by its number in the signature of the
        grammar (see `byron.g.signature`). The order of the nodes, of their
        children and of their parameters is kept, since the operators draw
        random choices from lists in that order. Parents are saved by id.
        """
        from byron.grammar.signature import signature
        from byron.registry import operator_key

        G = self._genome
        numbers = {id(e): i for i, e in enumerate(signature(self.top_frame).elements)}
        nodes = list()
        for n in G:
            element = type(G.nodes[n]['_selement'])
            if element is MacroZero:
                number = 'zero'
            elif id(element) in numbers:
                number = numbers[id(element)]
            else:
                raise SerializationError(
                    f"Can't serialize node {n!r} of individual {self.id}: its element {element!r}"
                    + " is not reachable from the top frame"
                )
            node = {
                'id': int(n),
                'element': number,
                'children': [int(c) for c in get_successors(NodeReference(G, n))],
            }
            if isinstance(G.nodes[n]['_selement'], MacroAlternative):
                node['form'] = G.nodes[n]['_selement'].form_path
            parameters = {k: p.to_json() for k, p in G.nodes[n].items() if isinstance(p, ParameterABC)}
            if parameters:
                node['parameters'] = parameters
            nodes.append(node)
        parents = list()
        for parent in self._lineage.parents if self._lineage else ():
            try:
                parents.append(parent.id)
            except ReferenceError:
                pass  # the parent is gone
        operator = operator_key(self._lineage.operator) if self._lineage and self._lineage.operator else None
        return {
            'id': self._id,
            'signature': self.signature,
            'fitness': None if self._fitness is None else self._fitness.to_json(),
            'age': self._age.to_json(),
            'lineage': {'operator': operator, 'parents': parents},
            'nodes': nodes,
        }

    def from_json(self, data: dict) -> None:
        """Rebuilds the genome with the elements of the current grammar.

        The individual must be new, with only `NODE_ZERO`. The lineage keeps
        the operator, not the parents, which only a population can find.

        Raises
        ------
        SerializationError
            If an element, a node or a parameter is missing.
        """
        # NOTE[GX]: elements are matched by number in the signature
        # (13-dec-2026)
        from byron.fitness import fitness_from_json
        from byron.grammar.signature import signature
        from byron.registry import match_operators
        from byron.status import get_operators

        assert list(self._genome) == [NODE_ZERO], f"{PARANOIA_VALUE_ERROR}: Can't deserialize into a non-empty genome"
        G = self._genome
        elements = signature(self.top_frame).elements
        structural = list()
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
        for d in data['nodes']:
            for child in d['children']:
                if Node(child) not in G:
                    raise SerializationError(f"node {d['id']} has a missing child {child}")
                G.add_edge(Node(d['id']), Node(child), _type=SYNTAX)
        # references need their own node, fastened, and their targets in place
        fasten_subtree_parameters(NodeReference(G, NODE_ZERO))
        for parameter, saved in structural:
            parameter.from_json(saved)
        self._id = data['id']
        self._fitness = fitness_from_json(data['fitness'])
        self._age = Age()
        self._age.from_json(data['age'])
        key = data['lineage']['operator']
        operator = match_operators([key], get_operators()).get(key)
        self._lineage = Lineage(operator, ())
        self.finalize()

    def finalize(self) -> None:
        """Marks the genotype as final.

        Genetic operators do it for their offspring, and a population for the
        individuals it receives. Changing the genotype afterward fails the
        paranoia checks. Finalizing again has no effect.
        """
        # NOTE[GX]: a state of its own: a finalized individual may still have
        # no fitness (26-dec-2026)
        if not self._finalized:
            self._finalized = True
            # for the paranoia checks; otherwise, cached at the first access
            self._fingerprint = self._compute_fingerprint() if __debug__ else None

    def aging(self, step: int = 1) -> None:
        """Makes the individual `step` generations older."""
        self.age += step

    def run_paranoia_checks(self) -> bool:
        """Runs the paranoia checks of the individual and its genome."""
        # ==[check genome (structural)]======================================
        assert self.genome == self._genome, f"{PARANOIA_VALUE_ERROR}: Panic!"
        assert self.genome == self.G, f"{PARANOIA_VALUE_ERROR}: Panic!"

        assert all(isinstance(n, Node) for n in self._genome.nodes), (
            f"{PARANOIA_TYPE_ERROR}: Genome index not a Byron Node"
        )

        assert self.genome == self._genome, f"{PARANOIA_VALUE_ERROR}: Panic: genome != _genome"
        assert nx.is_weakly_connected(self._genome), (
            f"{PARANOIA_VALUE_ERROR}: Genome of {self!r} is not a connected graph"
        )

        G = nx.MultiDiGraph()
        G.add_edges_from(self.G.edges)
        G.remove_node(NODE_ZERO)
        assert sum(1 for _ in nx.weakly_connected_components(G)) == 1, (
            f"{PARANOIA_TYPE_ERROR}: Individual is not a weakly connected graph"
        )

        assert nx.is_branching(self.syntactic_tree) and nx.is_weakly_connected(self.syntactic_tree), (
            f"{PARANOIA_VALUE_ERROR}: The syntactic tree of {self!r} is not a tree"
        )

        assert set(self.genome.nodes) == set(self.syntactic_tree.nodes), (
            f"{PARANOIA_VALUE_ERROR}: Node mismatch with syntactic tree: "
            + f"{set(self.genome.nodes) ^ set(self.syntactic_tree.nodes)}"
        )

        # ==[check genome (fitness)]=========================================
        assert self.finalized or not self.has_fitness, (
            f"{PARANOIA_VALUE_ERROR}: {self} has a fitness: expected a finalized individual"
        )

        # ==[check edges (semantic)]=========================================
        edges = self._genome.edges(keys=True, data=True)
        assert all('_type' in d for u, v, k, d in edges), f"{PARANOIA_VALUE_ERROR}: missing '_type' attribute"
        assert all(d['_type'] != SYNTAX or len(d) == 1 for u, v, k, d in edges), (
            f"{PARANOIA_VALUE_ERROR}: unknown attribute in tree edge"
        )
        tree_edges = [(u, v) for u, v, k, d in edges if d['_type'] == SYNTAX]
        assert len(tree_edges) == len(set(tree_edges)), f"{PARANOIA_VALUE_ERROR}: duplicated syntax edge"
        # NOTE[GX]: the key of a SYNTAX edge is 0, the first key networkx
        # gives (it cannot store None, which means "choose one"); the keys of
        # the LINK edges are parameter ids, which start at 1, so they never
        # collide with it (20-dec-2026)
        assert all(k == 0 for u, v, k, d in edges if d['_type'] == SYNTAX), (
            f"{PARANOIA_VALUE_ERROR}: syntax edge with a key other than 0: expected key 0"
            + " — the keys of the structure and of the references must not collide"
        )
        assert all(isinstance(k, int) and k >= 1 for u, v, k, d in edges if d['_type'] == LINK), (
            f"{PARANOIA_VALUE_ERROR}: link edge with a key that is not a parameter key: expected an int >= 1"
        )

        # ==[check nodes (semantic)]=========================================
        assert all('_selement' in d for n, d in self._genome.nodes(data=True)), (
            f"{PARANOIA_VALUE_ERROR}: Missing '_selement'"
        )
        assert all(
            (isinstance(d['_selement'], Macro) and d['_type'] == 'macro')
            or (isinstance(d['_selement'], FrameABC) and d['_type'] == 'frame')
            for n, d in self._genome.nodes(data=True)
        ), f"{PARANOIA_TYPE_ERROR}: a node holds an element of another kind than its '_type'"
        assert isinstance(self._genome.nodes[0]['_selement'], MacroZero), f"{PARANOIA_TYPE_ERROR}: Incorrect NodeZero"

        # ==[check structural parameter]=====================================
        # NOTE[GX]: the references are found from the instances, no longer from
        # the types, as they may be the form of an alternative (25-dec-2026)
        for node in (n for n, t in self._genome.nodes(data='_type') if t == MACRO):
            references = {
                name: reference
                for name in self._genome.nodes[node]['_selement'].parameter_types
                if (reference := self._genome.nodes[node][name].reference) is not None
            }
            for name, reference in references.items():
                assert sum(1 for u, v, k in self._genome.out_edges(node, keys=True) if k == reference.key) == 1, (
                    f"{PARANOIA_VALUE_ERROR}: Problem with parameter '{name}' {type(reference)}"
                )
            keys = [reference.key for reference in references.values()]
            for key in (k for u, v, k, t in self._genome.out_edges(node, data='_type', keys=True) if t == LINK):
                assert key in keys, f"{PARANOIA_VALUE_ERROR}: Unknown key {key} in none {node}"

        # graphs compare by identity: a copy of the genome is another genome
        assert all(
            fastened._node_reference == NodeReference(self._genome, n)
            for n in self._genome
            for p in self._genome.nodes[n].values()
            if isinstance(p, ParameterABC)
            for fastened in (*(p.levels if isinstance(p, ParameterAlternative) else ()), p.reference)
            if fastened is not None
        ), (
            f"{PARANOIA_VALUE_ERROR}: found a structural parameter fastened outside its individual:"
            + " expected its own node in the same genome"
        )

        structural_edges = [(u, v, k) for u, v, k, d in self._genome.edges(data='_type', keys=True) if d == LINK]
        assert len(structural_edges) == len(set(k for u, v, k in structural_edges)), (
            f"{PARANOIA_VALUE_ERROR}: Found duplicated keys in structural edges: "
            + f"{set(k for k, n in Counter(k for u, v, k in structural_edges).items() if n > 1)}"
        )
        structural_parameters = [p.reference for p in self.parameters if p.reference is not None]
        assert len(structural_edges) == len(structural_parameters), (
            f"{PARANOIA_VALUE_ERROR}: Inconsistent number of structural edges: "
            + f"found {len(structural_edges)}, expecting {len(structural_parameters)}"
        )
        assert set(k for u, v, k in structural_edges) == set(p._key for p in structural_parameters), (
            f"{PARANOIA_VALUE_ERROR}: Inconsistent keys in structural edges"
        )

        # the last one, as the checks above tell what is wrong
        return self._check_unchanged()

    def describe(
        self,
        *,
        include_fitness: bool = True,
        include_structure: bool = True,
        include_age: bool = True,
        include_lineage: bool = True,
        max_recursion: int | None = 0,
        _indent_level: str = '',
    ) -> str:
        """Describes the individual in a human-readable form.

        Parameters
        ----------
        include_fitness, include_structure, include_age, include_lineage
            Which pieces of information to include.
        max_recursion
            How deep to describe the parents; `None` for no limit.
        """
        # NOTE[GX]: fix, str(self) already holds fitness and age, which were
        # then repeated after the arrow; only the id is used here (23-dec-2026)
        desc = f"{'𝐢' if self.finalized else '𝕚'}{self._id}"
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
                f"""{n_frames} frame{'s' if n_frames != 1 else ''} and {n_macros} macro{'s' if n_macros != 1 else ''}"""
                + f""" ({n_params:,} parameter{'s' if n_params != 1 else ''} total"""
                + f""", {n_links:,} structural)"""
            )
        if include_age:
            delem.append(str(self.age))
        if include_lineage:
            delem.append(str(self.lineage))
        descr = f"""{_indent_level}{desc} ⇨ {' / '.join(delem)}"""
        if max_recursion is None or max_recursion > 0:
            if max_recursion is not None:
                max_recursion -= 1
            # NOTE[GX]: an individual built directly has no lineage, and the
            # loop raised AttributeError on None (19-dec-2026)
            for p in self.lineage.parents if self.lineage else ():
                try:
                    descr += '\n' + p.describe(
                        include_fitness=include_fitness,
                        include_structure=include_structure,
                        include_lineage=include_lineage,
                        max_recursion=max_recursion,
                        _indent_level=_indent_level + '  ',
                    )
                except ReferenceError:
                    pass
        return descr

    def discard_useless_components(self) -> None:
        """Removes the nodes that the body of the individual does not reach.

        The body is the first tree under node zero. Following `SYNTAX` and
        `LINK` edges forward, reaching a node keeps the whole tree under node
        zero that holds it, e.g., a subroutine reached through a reference to
        its first macro, or the tree of a frame parameter.
        """
        assert self._check_not_finalized("discard the useless components")
        # NOTE[GX]: follow the edges forward, not weakly: a tree that only
        # references a kept tree is not kept any more (17-dec-2026)
        G = self._genome
        tree = get_syntactic_tree(G)
        roots = {n: r for r in tree.successors(NODE_ZERO) for n in nx.dfs_preorder_nodes(tree, r)}
        reached = {NODE_ZERO}
        stack = [next(v for _, v in G.edges(NODE_ZERO))]
        while stack:
            nodes = set(nx.dfs_preorder_nodes(tree, stack.pop()))
            reached |= nodes
            # NOTE[GX]: fix, the roots were pushed in set order (18-dec-2026)
            stack.extend(sorted({roots[v] for u in nodes for _, v in G.out_edges(u) if v in roots} - reached))
        remove_nodes(G, [n for n in G if n not in reached])

    def create_phenotype(self, extra_parameters: dict | None = None, *, real_nodes: bool = False) -> str:
        """Writes the individual as the text of the program.

        The text is built at every call; `phenotype` caches it. The counters
        are always numbered from 1.

        Parameters
        ----------
        extra_parameters
            Parameters that override the standard ones.
        real_nodes
            If true, nodes are named after their ids in the genome, and the
            numbers of the counters are stored in it; by default, nodes are
            numbered in the order of the phenotype, as in
            `canonic_representation`, and the genome is not modified.

        Returns
        -------
        str
            The phenotype.
        """
        # NOTE[GX]: was `dump`, which always wrote the ids of the genome
        # (26-dec-2026)
        if not real_nodes:
            canonic = self.canonic_representation
            return canonic.create_phenotype(extra_parameters, real_nodes=True)

        # NOTE[GX]: fix, a partial dict replaced the defaults and the dump
        # raised KeyError; now it overrides them (16-dec-2026)
        extra_parameters = DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | (extra_parameters or dict())
        if extra_parameters['$stripped']:
            extra_parameters |= STRIPPED_PARAMETERS

        # =[Flatten the graph into a list of nodes]==========================
        tree = get_syntactic_tree(self._genome).copy()
        # NOTE[GX]: the trees of the frame parameters are written inside their
        # macros, not on their own (17-dec-2026)
        packed = Individual._packed_roots(self._genome)
        tree.remove_edges_from(list(tree.in_edges(packed)))

        for node in list(v for _, v in tree.edges(NODE_ZERO) if self.genome.nodes[v]['_selement'].FORCED_PARENT):
            target = self.genome.nodes[node]['_selement'].FORCED_PARENT
            tree.remove_edge(NODE_ZERO, node)
            parent = next(n for n, f in self.genome.nodes(data='_selement') if f.__class__ == target)
            tree.add_edge(parent, node)

        frame_list = Individual._recursive_flatten_frames(
            NodeReference(self.genome, NODE_ZERO), tree, extra_parameters, tuple(), list()
        )
        # NOTE[GX]: the top frame (the first child of node 0) may declare
        # $stripped or $dump_header in its extra parameters too (16-dec-2026)
        top_path = frame_list[1][1] if len(frame_list) > 1 else frame_list[0][1]
        if not Individual._path_parameters(extra_parameters, top_path)['$dump_header']:
            # node 0 holds the header, a MacroZero; skipping the node also
            # skips the text after it
            frame_list = [(nr, path) for nr, path in frame_list if nr.node != NODE_ZERO]

        # NOTE[GX]: number the counters before any text is written, as a macro
        # may show the parameters of a later one (26-dec-2026)
        Individual._number_counters(self._genome, tree, frame_list, count(1))
        return Individual._dump_frame_list(frame_list, tree, extra_parameters, packed)

    @staticmethod
    def _number_counters(G: nx.MultiDiGraph, tree: nx.DiGraph, frame_list: list, numbers: Iterator[int]) -> None:
        """Stores the numbers of the parameters numbered at dump.

        The numbers are taken from `numbers` in the order of the phenotype:
        node by node as in `frame_list`, within a macro in the order of the
        placeholders in its text, and the tree of a frame parameter where its
        placeholder is.
        """
        for nr, _ in frame_list:
            data = G.nodes[nr.node]
            names = [k for k, p in data.items() if isinstance(p, ParameterABC)]
            # parameters are stored by name, not in the order of the text
            if len(names) > 1:
                text = data['_selement'].text
                start = {k: m.start() if (m := re.search(rf'\{{{k}\b', text)) else len(text) for k in names}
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

    @staticmethod
    def _dump_frame_list(
        frame_list: list,
        tree: nx.DiGraph,
        extra_parameters: dict,
        packed: set,
        plain: tuple[type[FrameABC], ...] = (),
    ) -> str:
        """Writes the text of a flattened list of nodes.

        Each item of `frame_list` is a `(NodeReference, path)` pair, in the
        order of the phenotype. A frame parameter writes the text of its
        packed tree, and the root of a packed tree never gets a label. The
        subtree of a frame with a `STRIP` is written by `_dump_tree`, unless
        the frame is an instance of one of the classes in `plain`.
        """

        # =[Build a map of bunch parents to their children for separator logic]=
        bunch_children: dict[int, list[int]] = {}  # parent_node -> [child_nodes in order]
        for nr, path in frame_list:
            if len(path) >= 2:
                parent_selement = path[-2]  # The parent is second-to-last in path
                if hasattr(parent_selement, 'SEPARATOR') and parent_selement.SEPARATOR is not None:
                    # Find parent node
                    parent_node = None
                    for edge in tree.in_edges(nr.node):
                        parent_node = edge[0]
                        break
                    if parent_node is not None:
                        if parent_node not in bunch_children:
                            bunch_children[parent_node] = []
                        bunch_children[parent_node].append(nr.node)

        # =[Let's dump it]===================================================
        phenotype = ''
        stripped_depth = None  # the depth of the stripped frame just written
        for nr, path in frame_list:
            # the subtree of a stripped frame is already written
            if stripped_depth is not None and len(path) > stripped_depth:
                continue
            stripped_depth = None
            local_parameters = Individual._path_parameters(extra_parameters, path)
            local_parameters |= {'_node': NodeView(nr)}
            local_parameters |= {'_byron': Individual.BYRON}
            local_parameters |= nr.graph.nodes[nr.node]
            # NOTE[GX]: a frame parameter writes its packed tree, starting from
            # the extra parameters of the frames around the macro (17-dec-2026)
            local_parameters |= {
                k: Individual._dump_packed(
                    nr.graph,
                    tree,
                    p,
                    Individual._path_parameters(extra_parameters, path[:-1]),
                    packed,
                )
                for k, p in nr.graph.nodes[nr.node].items()
                if isinstance(p, ParameterFrameABC)
            }

            # --[separator for bunch children]-------------------------------
            # Check if this node is a child of a bunch with a separator
            # and if it's not the first child, prepend the separator
            if len(path) >= 2:
                parent_selement = path[-2]
                if hasattr(parent_selement, 'SEPARATOR') and parent_selement.SEPARATOR is not None:
                    # Find parent node
                    parent_node = None
                    for edge in tree.in_edges(nr.node):
                        parent_node = edge[0]
                        break
                    if parent_node is not None and parent_node in bunch_children:
                        children = bunch_children[parent_node]
                        if nr.node in children and children.index(nr.node) > 0:
                            phenotype += parent_selement.SEPARATOR

            # --[node]-------------------------------------------------------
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
            # --[stripped subtree]-------------------------------------------
            # NOTE[GX]: a frame with a STRIP, i.e., a `bnf`, writes its whole
            # subtree at once, as if it were a macro (26-dec-2026)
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
            # ---------------------------------------------------------------

            if not bag['$omit_from_dump']:
                phenotype += node_str
        # ===================================================================

        return phenotype

    @staticmethod
    def _dump_packed(
        G: nx.MultiDiGraph,
        tree: nx.DiGraph,
        parameter: ParameterFrameABC,
        context: dict,
        packed: set,
    ) -> str:
        """Writes the text of the tree of a frame parameter.

        The text starts from `context`, the extra parameters of the frames
        around the macro, and is processed as the `STRIP` of the parameter
        tells, see `_dump_tree`.
        """
        return Individual._dump_tree(NodeReference(G, parameter.value), tree, parameter.STRIP, context, packed, ())

    @staticmethod
    def _dump_tree(
        root: NodeReference,
        tree: nx.DiGraph,
        strip: str | Callable[[str], str] | None,
        context: dict,
        packed: set,
        plain: tuple[type[FrameABC], ...],
    ) -> str:
        """Writes the text of the tree below `root`, processed by `strip`.

        The text starts from `context`, the extra parameters of the elements
        around the tree. If `strip` is `' '`, `''` or `'sympy'`, the option
        `$stripped` is forced over them, and the macros are followed by the
        separator (a space for `'sympy'`); the elements of the tree may still
        set their own extra parameters. The text is then simplified by SymPy,
        or passed to the callable `strip`.

        The frames of the classes in `plain` ignore their own `STRIP`. All of
        them do under `'sympy'`: the terms of a subtree simplified on its own
        may change order, and `x * z + y` is not `x * y + z`. Under `''`, so do
        the frames that would join their macros with a space.
        """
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

    @staticmethod
    def _simplify_with_sympy(text: str) -> str:
        """Simplifies the text of a packed tree as an expression, with SymPy.

        The text is parsed with SymPy's `parse_expr`, which see at
        https://docs.sympy.org/latest/modules/parsing.html. SymPy may give a
        meaning to some elements of the text: its own names, such as `I`,
        `E`, `S` or `N`, and the transformations of its parser, e.g., the
        numbers and the power. Every name of the text is therefore a symbol,
        and `^` is a power, not an exclusive or. If the text is not an
        expression, a warning is logged and the text is returned as it is.
        SymPy evaluates constant arithmetic exactly, so a tree with huge
        constant powers, such as `9**8**9`, may take very long to simplify.

        Parameters
        ----------
        text : str
            The stripped text of the tree.

        Returns
        -------
        str
            The simplified expression, or `text` if it cannot be parsed.
        """
        # NOTE[GX]: the names of the text are symbols and `^` is a
        # power, so that SymPy's own names keep the meaning of the grammar;
        # a text that does not parse is kept as it is, with a warning
        # (18-dec-2026)
        import io
        import keyword
        import tokenize

        from sympy import Symbol
        from sympy.parsing.sympy_parser import convert_xor, parse_expr, standard_transformations

        try:
            tokens = tokenize.generate_tokens(io.StringIO(text).readline)
            names = {t.string for t in tokens if t.type == tokenize.NAME and not keyword.iskeyword(t.string)}
            local_dict = {name: Symbol(name) for name in names}
            parsed = parse_expr(
                text,
                local_dict=local_dict,
                transformations=standard_transformations + (convert_xor,),
            )
            return str(parsed)
        except Exception as error:  # SymPy and tokenize raise many kinds of errors
            user_warning(
                f"SymPy can't simplify the text {text!r}: {error} — the tree is not simplified",
                stacklevel_offset=1,
            )
            return text

    @staticmethod
    def _packed_roots(G: nx.MultiDiGraph) -> set:
        """The roots of the trees that frame parameters write in macros."""
        return {p.value for _, p in get_node_parameters(G) if isinstance(p, ParameterFrameABC)} - {None}

    @staticmethod
    def _path_parameters(extra_parameters: dict, path: tuple) -> dict:
        """Merges the extra parameters of the elements along a path.

        Later elements win. An element that declares `$stripped` forces the
        values of `STRIPPED_PARAMETERS` before its own extra parameters, so
        the values that it, or a later element, sets explicitly still win.
        """
        parameters = copy(extra_parameters)
        for element in path:
            if element.EXTRA_PARAMETERS.get('$stripped'):
                parameters |= STRIPPED_PARAMETERS
            parameters |= element.EXTRA_PARAMETERS
        return parameters

    @staticmethod
    def _recursive_flatten_frames(
        nr: NodeReference, T: nx.DiGraph, extra_parameters: dict, path: tuple, dump: list
    ) -> list:
        """Flattens the frames below a node into (node, path) pairs."""
        local_parameters = copy(extra_parameters)
        local_parameters |= nr.graph.nodes[nr.node]['_selement'].EXTRA_PARAMETERS

        path = tuple(list(path) + [nr.graph.nodes[nr.node]['_selement']])
        dump.append((NodeReference(nr.graph, nr.node), path))
        for n in [v for u, v in T.out_edges(nr.node)]:
            Individual._recursive_flatten_frames(NodeReference(nr.graph, n), T, local_parameters, path, dump)

        return dump

    @staticmethod
    def _dump_node_recursive(nr: NodeReference, T: nx.DiGraph, extra_parameters: dict, dump: str) -> str:
        """Recursively dumps a node and its successors as text."""
        local_parameters = extra_parameters | nr.graph.nodes[nr.node]
        local_parameters |= {'_node': NodeView(nr)}
        local_parameters |= {'_byron': Individual.BYRON}
        local_parameters |= nr.graph.nodes[nr.node]['_selement'].EXTRA_PARAMETERS

        # ==[NODE]============================================================
        bag = ValueBag(local_parameters)
        node_str = '{_text_before_node}'.format(**bag)
        if nr.graph.in_degree(nr.node) > 1:
            node_str += bag['_label'].format(**bag)
        if nr.graph.nodes[nr.node]['_type'] == MACRO:
            node_str += '{_text_before_macro}'.format(**bag)
            node_str += nr.graph.nodes[nr.node]['_selement'].dump(bag)
            if bag['$dump_node_info']:
                node_str += '  {_comment} 🖋 {_node.path_string} ➜ {_node.type_}'.format(**bag)
            node_str += '{_text_after_macro}'.format(**bag)
        elif nr.graph.nodes[nr.node]['_type'] == FRAME:
            node_str += '{_text_before_frame}'.format(**bag)
            if bag['$dump_node_info']:
                node_str += '{_comment} 🖋 {_node.path_string} ➜ {_node.type_}{_text_after_macro}'.format(**bag)
            node_str += '{_text_after_frame}'.format(**bag)
        node_str += '{_text_after_node}'.format(**bag)
        # ====================================================================

        dump += node_str
        for n in [v for u, v in T.out_edges(nr.node)]:
            dump = Individual._dump_node_recursive(NodeReference(nr.graph, n), T, local_parameters, dump)
        return dump
