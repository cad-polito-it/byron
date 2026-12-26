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

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

import math
import random
from collections.abc import MutableSequence, Sequence
from typing import Any

from byron.classes.jsonable import Jsonable, SerializationError
from byron.global_symbols import PARANOIA_VALUE_ERROR, notebook_mode
from byron.user_messages import syntax_warning_hint

__all__ = ["Randy"]


class Randy(Jsonable):
    """Safe, reproducible random numbers for EA applications."""

    SMALL_NUMBER = 1e-15
    LOG_FILENAME = 'randy.log'

    __slots__ = ['_calls', '_generator', '_saved_state']

    def __init__(self, seed: Any = 42) -> None:
        self._generator = random.Random(seed)
        self._calls = 0
        # with open(Randy.LOG_FILENAME, 'a') as fout:
        #    fout.write(f"Created new Randy: {self}\n")
        assert self._save_state()

    def __str__(self) -> str:
        return f"Randy @ {hex(id(self))} (state={self.state})"

    def __bool__(self) -> bool:
        return self.boolean()

    @property
    def state(self) -> tuple[Any, int]:
        """The state of the generator and the number of calls."""
        return self._generator.getstate(), self._calls

    @state.setter
    def state(self, state: tuple[Any, int]) -> None:
        self._generator.setstate(state[0])
        self._calls = state[1]
        assert self._save_state()

    def to_json(self) -> dict:
        """The state of the generator, as JSON-able data."""
        generator, calls = self.state
        return {'generator': generator, 'calls': calls}

    def from_json(self, data: dict) -> None:
        """Restores the state of the generator from JSON-able data."""
        try:
            version, internal, gauss = data['generator']
            self.state = ((version, tuple(internal), gauss), data['calls'])
        except (KeyError, TypeError, ValueError) as problem:
            raise SerializationError(f"Randy: invalid state: {problem}") from problem

    def _save_state(self) -> bool:
        """Saves the current state, for the consistency check."""
        self._saved_state = self.state
        return True

    def _check_saved_state(self) -> bool:
        """Checks that the state is the one last saved."""
        return self._saved_state == self.state

    def seed(self, seed: Any = None) -> None:
        """Seeds the generator; `None` seeds from the system."""
        assert (
            seed is not None
            or notebook_mode
            or syntax_warning_hint(
                "Random seed is None: results will not be reproducible (generally a bad idea when debugging)"
            )
        )
        self._generator = random.Random(seed)
        # NOTE[GX]: restart the counter, as __init__ does (15-dec-2026)
        self._calls = 0
        # with open(Randy.LOG_FILENAME, 'a') as fout:
        #    fout.write(f"New seed: {self}\n")
        assert self._save_state()

    @staticmethod
    # (Any: a and b may be None in the callers' annotations, see random_float)
    def _check_parameters(a: Any, b: Any, *, loc: float | None = None, strength: float | None = None) -> bool:
        """Checks the range, the location and the strength of a draw."""
        assert a <= b, f"{PARANOIA_VALUE_ERROR}: 'a' must precede 'b': found ({a}, {b})"
        assert strength is None or 0 <= strength <= 1, (
            f"{PARANOIA_VALUE_ERROR}: invalid strength (σ) {strength}: expected a value in [0, 1]"
        )
        assert loc is None or a <= loc <= b, f"{PARANOIA_VALUE_ERROR}: 'loc' ({loc}) not in [{a}, {b}]"
        if strength is None:
            strength = 1.0
        assert strength == 1.0 or loc is not None, (
            f"{PARANOIA_VALUE_ERROR}: 'loc' not specified: expected it with a strength below 1"
        )
        return True

    @staticmethod
    def _strength_to_scale(strength: float) -> float:
        """Maps a strength in [0, 1] to the scale of the distribution."""
        if strength > 0.999:
            return 50
        else:
            return math.sqrt(1 / (1 - strength) - 1)

    def random_float(
        self,
        a: float | None = 0,
        b: float | None = 1,
        *,
        loc: float | None = None,
        strength: float | None = 1.0,
    ) -> float:
        """A value in [a, b), obtained by perturbing `loc` by `strength`.

        A `strength` of `None` is 1.0, i.e., `loc` is ignored.
        """
        assert self._check_saved_state(), (
            "SystemError (paranoia check): Randy the Random internal state has been modified"
        )
        assert Randy._check_parameters(a, b, loc=loc, strength=strength)
        if strength is None:
            strength = 1.0
        self._calls += 1
        try:
            if loc is None or strength == 1.0:
                val = self._generator.random() * (b - a) + a
            else:
                scale = Randy._strength_to_scale(strength) * (b - a)
                offset = self._generator.gauss(0, scale)
                val = loc + offset
                if not a <= val < b:
                    val = self._generator.random() * (b - a) + a
        finally:
            assert self._save_state()
        return val

    def random_int(
        self,
        a: int,
        b: int,
        *,
        loc: int | None = None,
        strength: float | None = 1.0,
    ) -> int:
        """A value in [a, b), obtained by perturbing `loc` by `strength`.

        A `strength` of `None` is 1.0, i.e., `loc` is ignored.

        Raises
        ------
        ValueError
            If the range is empty, i.e., `a == b`.
        """
        assert self._check_saved_state(), (
            "SystemError (paranoia check): Randy the Random internal state has been modified"
        )
        assert Randy._check_parameters(a, b, loc=loc, strength=strength)
        if a >= b:
            raise ValueError(f"empty range [{a}, {b}): expected a < b — there is no integer to draw")
        if strength is None:
            strength = 1.0
        self._calls += 1
        try:
            if loc is None or strength == 1.0:
                val = self._generator.randint(a, b - 1)
            else:
                scale = Randy._strength_to_scale(strength) * (b - a) / 2
                offset = round(self._generator.gauss(0, scale))
                val = loc + offset
                if not a <= val < b:
                    val = self._generator.randint(a, b - 1)
        finally:
            assert self._save_state()
        return val

    def normal(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        """A normal draw, with mean `mu` and standard deviation `sigma`."""
        assert self._check_saved_state(), (
            "SystemError (paranoia check): Randy the Random internal state has been modified"
        )
        assert sigma >= 0, f"{PARANOIA_VALUE_ERROR}: invalid standard deviation {sigma}: expected a value ≥ 0"
        self._calls += 1
        try:
            val = self._generator.gauss(mu, sigma)
        finally:
            assert self._save_state()
        return val

    def choice(self, seq: Sequence[Any], loc: int | None = None, strength: float | None = None) -> Any:
        """Returns a random element of seq, perturbing index loc by strength."""
        assert loc is None or strength == 1 or 0 <= loc < len(seq), f"{PARANOIA_VALUE_ERROR}: loc ({loc}) out of range"
        index = self.random_int(0, len(seq), loc=loc, strength=strength)
        return seq[index]

    def boolean(self, p_true: float | None = None, p_false: float | None = None) -> bool:
        """Returns a boolean value with the given probability."""
        assert (
            (p_true is None or 0 <= p_true <= 1)
            and (p_false is None or 0 <= p_false <= 1)
            and (p_true is None or p_false is None or math.isclose(p_true + p_false, 1))
        ), f"{PARANOIA_VALUE_ERROR}: incorrect p_true/p_false: found {p_true}, {p_false}"

        if p_true is None and p_false is None:
            p_true = 0.5
        elif p_true is None and p_false is not None:
            p_true = 1 - p_false
        return self.random_float(0, 1) < p_true

    def shuffle(self, seq: MutableSequence) -> None:
        """Shuffles list x in place, and returns None."""
        assert self._check_saved_state(), (
            "SystemError (paranoia check): Randy the Random internal state has been modified"
        )
        self._generator.shuffle(seq)
        assert self._save_state()

    def weighted_choice(self, seq: Sequence[Any], p: Sequence[float]) -> Any:
        """Returns a random element from seq using the probabilities in p."""
        assert len(seq) == len(p), f"{PARANOIA_VALUE_ERROR}: different number of elements in seq and weights"
        assert math.isclose(sum(p), 1), f"{PARANOIA_VALUE_ERROR}: the weights sum to {sum(p)}: expected 1"
        r = self.random_float()
        return next(val for val, cp in ((v, sum(p[0 : i + 1])) for i, v in enumerate(seq)) if cp >= r)
