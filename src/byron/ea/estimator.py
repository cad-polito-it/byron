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
# v1 / February 2024 / Sacchet (MS)

__all__ = ["Estimator"]

from collections.abc import Callable, Sequence
from math import ceil, log, sqrt

from byron.classes import Population
from byron.classes.fitness import FitnessABC
from byron.classes.jsonable import Jsonable
from byron.fitness.basic import fitness_like
from byron.global_symbols import PARANOIA_VALUE_ERROR
from byron.randy import rrandom


class Estimator(Jsonable):
    _population: Population
    _time: int
    _horizon: int
    _operators: dict
    _rewards: Sequence[float]
    _probabilities: list[tuple]
    _near: FitnessABC | None
    _best: FitnessABC | None
    _temperature: float
    _max_t: float
    _exploit: bool

    class I:
        operator: Callable
        UCB: float
        LCB: float

        def __init__(self, operator: Callable, UCB: float, LCB: float) -> None:
            self.operator = operator
            self.UCB = UCB
            self.LCB = LCB

    def __init__(
        self,
        population: Population,
        time_horizon: int,
        rewards: Sequence[float] = (0.7, 0.3),
        operators: list[Callable] = None,
        fitness: FitnessABC | None = None,
        temperature: float = 0.85,
    ) -> None:
        self._population = population
        self._operators = dict([[o.__name__, self.I(o, 0, 0)] for o in operators])
        assert time_horizon > 0, (
            f"{PARANOIA_VALUE_ERROR}: invalid time horizon {time_horizon!r}: expected a positive integer"
        )
        self._horizon = time_horizon
        self._time = population.generation
        assert len(rewards) == 2, f"{PARANOIA_VALUE_ERROR}: invalid rewards {rewards!r}: expected two values"
        self._rewards = rewards
        self._probabilities = [(o, 1 / len(self._operators.keys())) for o in self._operators]
        self._exploit = False
        assert temperature > 0, (
            f"{PARANOIA_VALUE_ERROR}: invalid temperature {temperature!r}: expected a positive number"
        )
        self._temperature = temperature
        self._max_t = temperature
        self._best = None

        self.set_target(fitness)

    def set_target(self, fitness: FitnessABC | None) -> None:
        """Sets the target fitness, and the "near" mark derived from it."""
        # NOTE[CC]: fix C2, no target fitness means no "near" mark (15-dec-2026)
        # NOTE[CC]: fix M2, the mark is of the type of the target, with the same
        # tolerances (17-dec-2026)
        scaled = None if fitness is None else fitness * self._max_t  # ty: ignore[unsupported-operator]
        self._near = None if fitness is None else fitness_like(scaled, fitness)

    def to_json(self) -> dict:
        """The internal state, as JSON-able data, to resume a run."""
        return {
            'time': self._time,
            'probabilities': [[o, p] for o, p in self._probabilities],
            'bounds': {name: [i.UCB, i.LCB] for name, i in self._operators.items()},
            'exploit': self._exploit,
            'temperature': self._temperature,
            'best': None if self._best is None else self._best.to_json(),
        }

    def from_json(self, state: dict) -> None:
        # NOTE[CC]: restore what a checkpoint saved, ignoring the operators that
        # no longer exist (13-dec-2026)
        from byron.fitness import fitness_from_json

        self._time = state['time']
        self._probabilities = [(o, p) for o, p in state['probabilities'] if o in self._operators]
        for name, (ucb, lcb) in state['bounds'].items():
            if name in self._operators:
                self._operators[name].UCB, self._operators[name].LCB = ucb, lcb
        self._exploit = state['exploit']
        self._temperature = state['temperature']
        self._best = fitness_from_json(state['best'])

    def _compute_confidence_interval(self, op: int, max_l: float) -> float:
        if self._operators[op].operator.stats.calls == 0:
            self._operators[op].UCB = 0
            self._operators[op].LCB = 0
            return max_l
        # compute confidence radius r(a)
        conf_radius = sqrt(2 * log(self._horizon) / self._operators[op].operator.stats.calls)
        # compute mean reward mu(a)
        # creation of a better individual w.r.t. parents is highly rewarded
        # creation of a correct offspring is also rewarded in order to rapidly
        # rule out operators that are not able to create a valid individual
        mean_rew = (
            self._operators[op].operator.stats.successes * self._rewards[0]
            + self._operators[op].operator.stats.offspring * self._rewards[1]
        ) / self._operators[op].operator.stats.calls
        self._operators[op].UCB = mean_rew + conf_radius
        self._operators[op].LCB = mean_rew - conf_radius
        if self._operators[op].LCB > max_l:
            return self._operators[op].LCB
        else:
            return max_l

    def _update(self) -> None:
        if self._time < self._population.generation:
            self._time = self._population.generation

            if self._exploit:
                if self._temperature > self._max_t * 0.15:
                    self._temperature *= 0.95
                else:
                    self._temperature *= 1.05

            # Successive Elimination Algorithm
            max_l = 0
            for op, _ in self._probabilities:
                max_l = self._compute_confidence_interval(op, max_l)
            # check max LCB against every operator so that, if repeated failures
            # happen between the chosen operators, when LCB decreases, we
            # automatically select also previously excluded operators
            valid_operators = [i for i in self._operators if self._operators[i].UCB >= max_l]
            self._probabilities = [(o, 1 / len(valid_operators)) for o in valid_operators]

            # every quarter of the run check again also discarded operators
            if self._time % ceil(self._horizon / 4) == 0:
                self._probabilities = [(o, 1 / len(self._operators.keys())) for o in self._operators]

    def take(self) -> Callable:
        return self._operators[
            rrandom.weighted_choice([p[0] for p in self._probabilities], [p[1] for p in self._probabilities])
        ].operator

    # TODO: Remove use_entropy when entropy will be fully implemented
    def strength(self, use_entropy: bool) -> float:
        self._update()
        # check fitness but also check entropy to avoid excessive reduction in
        # diversity in the population
        if self._near is not None and self._population[0].fitness > self._near:
            if self._best is None:
                self._best = self._population[0].fitness
            if self._best >= self._population[0].fitness:
                self._exploit = False
            elif use_entropy:
                # if every individual in population is different,
                # entropy == log(len(population)) -> with temperature it's
                # possible to tweak how many individuals (in %) need to be
                # different
                if self._population.entropy >= log(len(self._population) * (1 - self._temperature)):
                    self._best = self._population[0].fitness
                    self._exploit = True
            else:
                self._best = self._population[0].fitness
                self._exploit = True
            return self._temperature
        else:
            return 1
