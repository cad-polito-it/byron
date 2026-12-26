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

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['Population']

from collections.abc import Callable, Iterable, Iterator, Sequence
from copy import copy
from typing import Any, Self, overload

from rich.console import Console

from byron import logging as byron_logging
from byron.classes.fitness import FitnessABC
from byron.classes.individual import Individual, Lineage
from byron.classes.jsonable import Jsonable, SerializationError
from byron.classes.node import NODE_ZERO
from byron.classes.selement import SElement
from byron.global_symbols import (
    DEFAULT_EXTRA_PARAMETERS,
    DEFAULT_OPTIONS,
    PARANOIA_VALUE_ERROR,
    __version__,
)
from byron.tools.entropy import calculate_delta_entropies, calculate_entropy
from byron.user_messages.checks import check_valid_type, check_valid_types
from byron.user_messages.messaging import user_warning

POPULATION_FORMAT = 'byron-population/1'
MAX_REASONS = 5  # in the warning about dropped individuals


class Population(Iterable, Jsonable):
    """A collection of individuals evolving together.

    The population holds the individuals, the operators used to initialize and
    to evolve them, and the generation counter. It can be iterated, indexed, and
    extended or reduced with `+=` and `-=`.

    Attributes
    ----------
    operators_gen0
        The operators that generate the initial individuals.
    operators
        The genetic operators that generate the offspring.
    top_frame
        The top frame of the genomes.
    individuals
        The individuals in the population.
    generation
        The current generation.
    entropy
        The Shannon entropy of the population, in bits.
    delta_entropies
        The variation of the entropy caused by each individual.
    """

    _top_frame: type[SElement]
    _fitness_function: Callable[[Any], FitnessABC]
    _individuals: list[Individual]
    _memory: set | None
    _generation: int
    _operators_gen0: list[Callable[[], list[Individual]]]
    _operators: list[Callable[[], list[Individual]]]

    def __init__(
        self,
        top_frame: type[SElement],
        extra_parameters: dict | None = None,
        *,
        memory: bool = False,
    ) -> None:
        assert check_valid_types(top_frame, SElement, subclass=True)
        assert extra_parameters is None or check_valid_type(extra_parameters, dict)
        self._top_frame = top_frame
        if extra_parameters is None:
            extra_parameters = dict()
        self._population_extra_parameters = DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | extra_parameters
        self._unsaved_parameters: tuple[str, ...] = tuple()  # already reported by to_json
        self._individuals = list()
        # what an EA needs to resume a run, saved in JSON checkpoints
        self.ea_state: dict = dict()
        self._generation = -1
        if memory:
            self._memory = set()
        else:
            self._memory = None

    @property
    def operators_gen0(self) -> list[Callable[[], list[Individual]]]:
        """The operators that generate the initial individuals."""
        return self._operators_gen0

    @operators_gen0.setter
    def operators_gen0(self, value: list[Callable[[], list[Individual]]]) -> None:
        assert value, f"{PARANOIA_VALUE_ERROR}: No initializers"
        self._operators_gen0 = list(value)

    @property
    def operators(self) -> list[Callable[[], list[Individual]]]:
        """The genetic operators that generate the offspring."""
        return self._operators

    @operators.setter
    def operators(self, value: list[Callable[[], list[Individual]]]) -> None:
        assert value, f"{PARANOIA_VALUE_ERROR}: No genetic operators"
        self._operators = list(value)

    @property
    def top_frame(self) -> type[SElement]:
        """The top frame of the genomes."""
        return self._top_frame

    @property
    def individuals(self) -> list[Individual]:
        """The individuals in the population."""
        return self._individuals

    @property
    def population_extra_parameters(self) -> dict:
        """A copy of the extra parameters used to dump the individuals."""
        return copy(self._population_extra_parameters)

    def update_extra_parameters(self, extra_parameters: dict) -> None:
        """Sets some extra parameters of the population, over the current ones.

        The others keep their values, e.g., those loaded from a checkpoint.

        Parameters
        ----------
        extra_parameters : dict
            The extra parameters to set, by name.
        """
        assert check_valid_type(extra_parameters, dict)
        self._population_extra_parameters |= extra_parameters

    @property
    def generation(self) -> int:
        """The current generation."""
        return self._generation

    @generation.setter
    def generation(self, value: int) -> None:
        self._generation = value

    def __iter__(self) -> Iterator[tuple[int, Individual]]:
        return enumerate(self._individuals)

    @property
    def individuals_without_fitness(self) -> tuple[tuple[int, Individual], ...]:
        """The pairs (index, individual) of the individuals to evaluate."""
        return tuple(filter(lambda x: not x[1].has_fitness, enumerate(self._individuals)))

    @property
    def individuals_with_fitness(self) -> tuple[tuple[int, Individual], ...]:
        """The pairs (index, individual) of the evaluated individuals."""
        return tuple(filter(lambda x: x[1].has_fitness, enumerate(self._individuals)))

    @property
    def entropy(self) -> float:
        """The Shannon entropy of the population, in bits.

        The population is a single message: the symbols of all its individuals
        (`Individual.symbols`), with their repetitions.
        """
        return calculate_entropy(i.symbols for i in self._individuals)

    @property
    def delta_entropies(self) -> list[float]:
        """The variation of the entropy caused by each individual, in order.

        It is the entropy of the population minus the entropy without the
        individual: the higher, the more diversity the individual adds.
        """
        # NOTE[GX]: a list, as a dictionary would hold only one of the
        # individuals with the same genotype (26-dec-2026)
        return calculate_delta_entropies([i.symbols for i in self._individuals])

    @overload
    def __getitem__(self, item: int) -> Individual: ...

    @overload
    def __getitem__(self, item: slice) -> list[Individual]: ...

    def __getitem__(self, item: int | slice) -> Individual | list[Individual]:
        return self._individuals[item]

    def __len__(self) -> int:
        return len(self._individuals)

    @staticmethod
    def _count_components(i: Individual) -> int:
        """Counts the weakly connected components of a genome, root excluded."""
        import networkx as nx

        graph = nx.MultiDiGraph()
        graph.add_edges_from(i.G.edges)
        graph.remove_node(NODE_ZERO)
        return sum(1 for _ in nx.weakly_connected_components(graph))

    def picker_stats(self, console: Console | None = None, inactive: bool = False) -> None:
        """Prints the internal status of the operator picker, as a Rich table.

        One row per active operator: the probability of being picked next, and
        the index of the bandit; the operators that cannot be picked are shown,
        dimmed, only if `inactive` is true. It reads what `simple_ea` saves in
        `ea_state`, the state and the arguments of the picker, so it also works
        on a population loaded from a checkpoint. It returns nothing, so that a
        notebook does not show the table twice.

        Parameters
        ----------
        console : Console, optional
            The Rich console to print to; a new one on standard output if
            None.
        inactive : bool, default False
            Show also the operators that cannot be picked (probability 0).
        """

        from byron.ea.operator_picker import OperatorPicker
        from byron.registry import match_operators
        from byron.status import get_operators

        state = self.ea_state.get('operator_picker')
        if not state:
            byron_logging.warning(
                "Population: no state of the operator picker: expected a population evolved by simple_ea"
            )
            return
        operators = list(match_operators(state['arms'], get_operators()).values())
        picker = OperatorPicker.from_saved(operators, self.ea_state.get('operator_picker_init', dict()), state)
        (console or Console()).print(picker.table(inactive=inactive))

    def to_json(self) -> dict:
        """The population and the state of the run, as JSON-able data.

        Saving it is a checkpoint, and restoring it with `from_json` resumes
        the run: besides the individuals and the grammar, it holds the random
        generator, the global counters, the statistics of the operators, and
        what the EA keeps in `ea_state`. Each individual also comes with its
        phenotype, for the convenience of the reader.
        """
        # NOTE[GX]: everything needed to resume a run (13-dec-2026)
        from byron.grammar.signature import signature
        from byron.status import state_to_json

        extra_parameters = self.population_extra_parameters
        unsaved = tuple(sorted(k for k, v in extra_parameters.items() if not _is_json_scalar(v)))
        if unsaved and unsaved != self._unsaved_parameters:
            user_warning(
                f"Population: the extra parameters {', '.join(unsaved)} are not saved:"
                + " expected None, a bool, an int, a float or a str"
                + " — after loading, they take the global defaults, unless given again"
            )
        self._unsaved_parameters = unsaved
        # NOTE[GX]: create the phenotypes first, as it numbers the counters that
        # are saved; real nodes, as saved with the genome (26-dec-2026)
        phenotypes = [i.create_phenotype(extra_parameters, real_nodes=True) for i in self._individuals]
        return {
            'format': POPULATION_FORMAT,
            'byron_version': __version__,
            'grammar': signature(self._top_frame).description,
            'generation': self._generation,
            'extra_parameters': {k: v for k, v in extra_parameters.items() if _is_json_scalar(v)},
            'ea_state': self.ea_state,
            'individuals': [i.to_json() | {'phenotype': p} for i, p in zip(self._individuals, phenotypes, strict=True)],
            'state': state_to_json(),
        }

    def from_json(self, data: dict) -> None:
        """Restores a population, and the state of its run if `data` has it.

        The population must be new, for the current grammar. If the saved
        grammar differs, a warning lists the differences; individuals are
        rebuilt with the elements of the current grammar, and those that
        cannot be rebuilt or are not valid are dropped with a warning. The
        global counters always move past the loaded ids; the random generator
        and the statistics of the operators are restored only if `data`
        holds them in its `state`.

        Raises
        ------
        SerializationError
            If `data` is not a serialized population.
        """
        # NOTE[GX]: warn on a different grammar, drop what fails (13-dec-2026)
        import weakref

        from byron.grammar.signature import GrammarSignature, signature
        from byron.status import state_from_json

        if not isinstance(data, dict) or data.get('format') != POPULATION_FORMAT:
            raise SerializationError(f"Not a serialized Byron population: expected format {POPULATION_FORMAT!r}")
        assert not self._individuals, f"{PARANOIA_VALUE_ERROR}: Can't deserialize into a non-empty population"
        current = signature(self._top_frame)
        saved = GrammarSignature.from_description(data['grammar'])
        if saved != current:
            user_warning(
                f"Population: the saved grammar differs from the current one:\n{saved.summarize_diff(current)}\n"
                + "— the individuals are rebuilt with the current grammar, and the invalid ones are dropped"
            )
        self._generation = data['generation']
        self._population_extra_parameters |= data['extra_parameters']
        self.ea_state = data['ea_state']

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
        for d in data['individuals']:
            if d['id'] in individuals:
                # the parents that are still in the population
                parents = tuple(weakref.proxy(individuals[p]) for p in d['lineage']['parents'] if p in individuals)
                individuals[d['id']]._lineage = Lineage(individuals[d['id']].lineage.operator, parents)
        self._individuals.extend(individuals.values())
        if reasons:
            user_warning(
                f"Population: {len(reasons)} of {len(data['individuals'])} individuals were dropped:\n"
                + '\n'.join(f"  {r}" for r in reasons[:MAX_REASONS])
                + (f"\n  … and {len(reasons) - MAX_REASONS} more" if len(reasons) > MAX_REASONS else '')
            )

        # new nodes and individuals must never collide with the loaded ones
        state_from_json(
            data.get('state') or dict(),
            nodes=(n for i in self._individuals for n in i.genome),
            individuals=(i.id for i in self._individuals),
        )

    def _check_signatures(self, individuals: Sequence[Individual]) -> None:
        """Warns about individuals created from a different grammar."""
        # NOTE[GX]: compare the grammar recorded in each individual with the
        # current one; a mismatch is only a warning (13-dec-2026)
        from byron.grammar.signature import signature

        current = signature(self._top_frame).digest
        strangers = [i for i in individuals if i.signature != current]
        if strangers:
            user_warning(
                f"Population: {len(strangers)} individual(s) come from a different grammar: expected signature"
                + f" {current[:12]}…, found {', '.join(sorted({i.signature[:12] + '…' for i in strangers}))}"
                + " — was the grammar changed after creating them?"
            )

    def __iadd__(self, individual: Sequence[Individual]) -> Self:
        assert check_valid_types(individual, Sequence)
        assert all(check_valid_types(i, Individual) for i in individual)
        assert all(i.run_paranoia_checks() for i in individual)
        self._check_signatures(individual)
        self._generation += 1
        for i in individual:
            i.finalize()  # no effect on the offspring of the operators
            i.age.birth = self._generation
            i.age.apparent_age = 0
            self._individuals.append(i)
        if self._memory is not None:
            self._memory |= set(individual)
        return self

    def __isub__(self, individual: Sequence[Individual]) -> Self:
        assert check_valid_types(individual, Sequence)
        assert all(check_valid_types(i, Individual) for i in individual)
        assert all(i.valid for i in individual), f"{PARANOIA_VALUE_ERROR}: invalid individual"
        # NOTE[GX]: fix L5, remove by identity, in one pass: `list.remove` was
        # slow, and it would remove the first individual with the same genotype
        # (26-dec-2026)
        victims = {id(i) for i in individual}
        self._individuals[:] = [i for i in self._individuals if id(i) not in victims]
        return self

    def __str__(self) -> str:
        return (
            f"{self.__class__.__name__} @ {hex(id(self))} (top frame: {self.top_frame.__name__})"
            + "\n• "
            + "\n• ".join(str(i) for i in self._individuals)
        )

    def dump_individual(self, ind: int | Individual, extra_parameters: dict | None = None) -> str:
        """Dumps an individual (or the one at an index) as the program text.

        The text is `Individual.phenotype`, cached, unless the extra
        parameters of the population, or those given, are not the standard.
        """
        if isinstance(ind, int):
            ind = self.individuals[ind]
        if extra_parameters is None:
            extra_parameters = dict()
        assert extra_parameters is None or check_valid_type(extra_parameters, dict)
        parameters = self.population_extra_parameters | extra_parameters
        if parameters == DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS:
            return ind.phenotype
        return ind.create_phenotype(parameters)

    def evaluate(self) -> None:
        """Not implemented."""
        raise NotImplementedError
        whole_pop = [self.dump_individual(i) for i in self.individuals]
        result = self._evaluator._evaluate(whole_pop)
        if byron_logging.get_level() <= byron_logging.DEBUG:
            for i, f in enumerate(result):
                byron_logging.debug("evaluate: Individual %2d: %s", i, f)
        for i, f in zip(self.individuals, result):
            i.fitness = f

    def sort(self) -> None:
        """Sorts the population from the fittest to the least fit."""

        # NOTE[GX]: lists and ids, not sets of individuals, which would drop
        # those with the same genotype as another (26-dec-2026)
        sorted_: list[Individual] = list()
        individuals = list(self._individuals)

        while individuals:
            pareto = [
                i1
                for i1 in individuals
                if not any(i1.fitness != i2.fitness and i2.fitness >> i1.fitness for i2 in individuals)
            ]
            # a cyclic dominance would leave no front: take everybody, to end
            pareto = pareto or individuals
            taken = {id(i) for i in pareto}
            individuals = [i for i in individuals if id(i) not in taken]
            sorted_ += sorted(pareto, key=lambda i: (i.fitness, -i.id))

        self._individuals = sorted_

    def aging(self, step: int = 1, num_heroes: int | None = None) -> None:
        """Makes the individuals older, but the first `num_heroes`."""
        for i in self._individuals[num_heroes:]:
            i.aging(step)

    def get_elders(self, lifespan: int, num_heroes: int | None = None) -> list[Individual]:
        """Returns the individuals older than `lifespan`, but the heroes."""
        return [i for i in self._individuals[num_heroes:] if i.age.apparent_age > lifespan]

    def life_cycle(self, lifespan: int, step: int = 1, num_heroes: int | None = None) -> None:
        """Ages the individuals and drops the ones older than `lifespan`."""
        self.aging(step, num_heroes)
        self -= self.get_elders(lifespan, num_heroes)


def _is_json_scalar(value: Any) -> bool:
    """Tells whether an extra parameter can be saved in a checkpoint."""
    return value is None or isinstance(value, (bool, int, float, str))
