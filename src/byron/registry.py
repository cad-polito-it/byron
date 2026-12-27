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

# NOTE[GX]: This file contains code that some programmer may find upsetting

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = [
    "Statistics",
    "fitness_function",
    "genetic_operator",
    "get_byron_type",
    "match_operators",
    "operator_key",
]

import weakref
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from functools import wraps
from typing import Any

from byron import fitness
from byron.classes import monitor
from byron.classes.fitness import FitnessABC
from byron.classes.frame import FrameABC
from byron.classes.individual import Brood, Individual, Lineage
from byron.classes.jsonable import Jsonable
from byron.fitness_log import FitnessLog
from byron.global_symbols import (
    BYRON_TAG,
    FITNESS_FUNCTION,
    GENETIC_OPERATOR,
    PARANOIA_TYPE_ERROR,
    PARANOIA_VALUE_ERROR,
)
from byron.tools.graph import reorder
from byron.user_messages import ByronOperatorFailure, check_value_range

# (Any: the wrappers carry attributes, such as stats, unknown to Callable)
GENETIC_OPERATORS: dict[tuple[str, str], Any] = dict()
FITNESS_FUNCTIONS: dict[tuple[str, str], Any] = dict()


def _genetic_operator_mutation_proto(parent: Individual, strength: float = 1.0) -> list[Individual] | None:
    """Example of signature for a mutation genetic operator"""
    raise NotImplementedError


def _genetic_operator_xover_proto(p1: Individual, p2: Individual) -> list[Individual] | None:
    """Example of signature for a crossover genetic operator"""
    raise NotImplementedError


def _genetic_operator_initializer_proto(top_frame: FrameABC) -> list[Individual] | None:
    """Example of signature for an initializer genetic operator"""
    raise NotImplementedError


def get_byron_type(object: Any) -> str | None:  # (Any: any object, its attributes are unknown)
    """Returns the `type` attribute of a Byron-decorated object, or `None`."""
    if not hasattr(object, '_byron_') or object._byron_ != BYRON_TAG or not hasattr(object, "type"):
        return None
    return object.type


# NOTE[GX]: fix M8, operators with the same name shared one entry in the
# saved states: key them by module and qualified name (26-dec-2026)
def operator_key(operator: Any) -> str:  # (Any: an operator, or any function)
    """The key of a genetic operator in the saved states: module and name."""
    return f'{operator.__module__}.{operator.__qualname__}'


def match_operators(keys: Iterable[str], operators: Iterable[Any]) -> dict[str, Any]:
    """Finds the genetic operators that the keys of a saved state stand for.

    Parameters
    ----------
    keys
        The keys written by `operator_key`; the plain names found in the
        checkpoints saved before 26-Dec-2026 are accepted too.
    operators
        The operators to look among.

    Returns
    -------
    dict[str, Any]
        The operator of each key, in the order of the keys; those that match
        no operator are left out.
    """
    operators = list(operators)
    # a plain name has no dots, so it is never mistaken for a key; when more
    # operators share it, the last one is the one that was saved
    known = {op.__name__: op for op in operators} | {operator_key(op): op for op in operators}
    return {key: known[key] for key in keys if key in known}


@dataclass(slots=True)
class Statistics(Jsonable):
    """Class for keeping stats of a genetic operator."""

    calls: int = 0
    aborts: int = 0
    offspring: int = 0
    failures: int = 0
    successes: int = 0

    def to_json(self) -> dict:
        """The counters, as JSON-able data."""
        return {k: getattr(self, k) for k in ('calls', 'aborts', 'offspring', 'failures', 'successes')}

    def from_json(self, data: dict) -> None:
        """Restores the statistics from JSON-able data."""
        for key, value in data.items():
            setattr(self, key, value)

    @staticmethod
    def nice(number: int, tag: str, plural: str | None = None) -> str:
        """Returns `number` and `tag`, pluralized when needed."""
        # NOTE[GX]: `plural` for the nouns that do not take an 's', as
        # 'offspring' (22-dec-2026)
        plural = plural or f"{tag}s"
        if number == 0:
            return f"no {plural}"
        elif number == 1:
            return f"1 {tag}"
        else:
            return f"{number:,} {plural}"

    def __str__(self) -> str:
        return (
            Statistics.nice(self.calls, "call")
            + "; "
            + Statistics.nice(self.aborts, "abort")
            + "; "
            + Statistics.nice(self.offspring, "offspring", "offspring")
            + (' (😱)' if self.calls == self.aborts else '')
            + (f' (👍{self.successes:,} 👎{self.failures:,})' if self.successes or self.failures else '')
        )


def fitness_function(
    func: Callable[..., Any] | None = None,
    /,
    *,
    type_: Callable[[Any], FitnessABC] | None = None,
    backend: str | None = 'list',
    max_log_size: int | None = FitnessLog.DEFAULT_MAX_SIZE,
) -> Callable[..., Any]:
    """Decorates a fitness function so that its results are fitness objects.

    The function can be used both bare and with arguments.

    Parameters
    ----------
    func
        The fitness function.
    type_
        The callable that turns a result into a fitness.
    backend
        The backend of the log of the fitness values.
    max_log_size
        The maximum number of values kept in the log.
    """
    # (Any: the wrapper keeps the signature of func, which is not known here)
    if type_ is None:
        type_ = lambda f: fitness.make_fitness(f)
    log_ = FitnessLog(backend, max_size=max_log_size)

    @wraps(func)
    def wrapper(*args: Any, log: FitnessLog = log_, **kwargs: Any) -> FitnessABC:
        """Calls the function, converts and logs the result."""
        result = type_(func(*args, **kwargs))
        log += result
        return result

    wrapper._byron_ = BYRON_TAG
    wrapper.type = FITNESS_FUNCTION
    # NOTE[GX]: for the default result of an evaluator (27-dec-2026)
    wrapper.to_fitness = type_

    if func is None:
        # called with args... let's roll again
        return lambda f: fitness_function(f, type_=type_, backend=backend, max_log_size=max_log_size)
    else:
        FITNESS_FUNCTIONS[(func.__module__, getattr(func, '__qualname__', repr(func)))] = wrapper
        return wrapper


def genetic_operator(*, num_parents: int | None = 1) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    r"""Registers a function as a "genetic operator"

    A genetic operator creates individuals. A genetic operator is given
    `num_parents` individuals and produces a list of new individuals (the
    offspring). If the operator returns an empty list or `None`, or if it raises
    a `ByronOperatorFailure` exception, it is considered to have aborted.

    Genetic operators get any number of parents as arguments and the `strength`
    as mandatory keyword argument. That is:

    >>> def custom_operator(*, strength=1.0) -> list[Individual] | None:

    Historically, genetic operators are classified either as *mutation
    operators*, when `num_parents == 1`, or *recombination operators*, when
    `num_parents >= 2`. byron handles a third class: the *initializers*, when
    `num_parent == None`. Initializers are called before the first generation,
    when the population is empty, and get as argument only the `top_frame` of
    individuals (that is: no *parent* is needed, as there are none available,
    yet). Also, the `strength` is missing. That is:

    >>> def initializer(top_frame) -> list[Individual] | None:

    If an operator does not require a parent, but it is supposed to be called
    after initialization, set `num_parents = 0`. It will be called with an empty
    individual as argument (i.e., only NODE_ZERO)
    """

    assert num_parents is None or check_value_range(num_parents, 0)  # allow 0 parents

    # (Any: func is any function, and its __qualname__ is used as key)
    def decorator(func: Any) -> Callable[..., Any]:
        """Decorates a function as a genetic operator."""

        @monitor.failure_rate
        @wraps(func)
        def wrapper(*args: Individual | FrameABC, **kwargs: Any) -> list[Individual]:
            """Checks the parents, calls the operator and validates the
            offspring.
            """
            assert all(i.__class__ == args[0].__class__ for i in args), (
                f"{PARANOIA_VALUE_ERROR}: Can't mate different objects: {args}"
            )
            assert all(not isinstance(i, Individual) or i.top_frame == args[0].top_frame for i in args), (
                f"{PARANOIA_VALUE_ERROR}: Can't mate individuals with different top_frame: {args}"
            )

            assert kwargs.get('strength', 1.0) > 0, (
                f"{PARANOIA_VALUE_ERROR}: strength {kwargs['strength']!r}: expected a positive strength"
                + " — hint: 0 would make the operator a no-op"
            )

            wrapper.stats.calls += 1

            # Only ByronOperatorFailure counts as an
            # abort; any other exception reaches the caller on purpose.
            try:
                offspring = func(*args, **kwargs)
            except ByronOperatorFailure as failure:
                # NOTE[GX]: the reasons of the aborts, for the messages of
                # the callers that give up, e.g., simple_ea (22-dec-2026)
                wrapper.abort_reasons[str(failure) or "no reason given"] += 1
                offspring = list()
            else:
                if offspring is None:
                    offspring = []

            assert all(isinstance(i, Individual) for i in offspring), (
                f"{PARANOIA_TYPE_ERROR}: offspring {offspring!r}: expected list['Individual']"
            )
            # an operator may return individuals that another one finalized
            for i in (i for i in offspring if not i.finalized):
                i.discard_useless_components()
                # NOTE[GX]: sort the children of every node by the `_order`
                # of their element, before the checks, so that an order the
                # grammar forbids is dropped like any other invalid offspring
                # (19-dec-2026)
                reorder(i.genome)
            offspring = [i for i in offspring if i.valid]
            # NOTE[GX]: an offspring identical to one of its parents is a
            # no-op, and is dropped like an invalid one (22-dec-2026)
            parents = [a for a in args if isinstance(a, Individual)]
            if parents and offspring:
                known = {p.fingerprint for p in parents}
                offspring = [i for i in offspring if i.fingerprint not in known]
            # NOTE[GX]: the offspring of a call share a brood, so that the call
            # counts one success or failure at most (22-dec-2026)
            brood = Brood(len(offspring))
            for i in offspring:
                i._lineage = Lineage(wrapper, tuple(weakref.proxy(a) for a in parents), brood)
                # NOTE[GX]: from here on the genotype is final (26-dec-2026)
                i.finalize()
            if offspring:
                wrapper.stats.offspring += len(offspring)
            else:
                wrapper.stats.aborts += 1
            return offspring

        wrapper._byron_ = BYRON_TAG
        wrapper.type = GENETIC_OPERATOR
        wrapper.num_parents = num_parents
        wrapper.stats = Statistics()
        wrapper.abort_reasons = Counter()

        GENETIC_OPERATORS[(func.__module__, func.__qualname__)] = wrapper
        return wrapper

    return decorator
