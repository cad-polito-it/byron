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

__all__ = ["USER_PARAMETER", "ValueBag"]

import re
from collections.abc import ItemsView, Iterable, Iterator, KeysView, Mapping, ValuesView
from typing import Any

from byron.global_symbols import PARANOIA_VALUE_ERROR
from byron.user_messages import check_valid_type

USER_PARAMETER = re.compile(r"[a-z][a-z_0-9]*", re.IGNORECASE)


class ValueBag(dict):
    """A wrapper around a dictionary for reading parameters and options.

    A "safe key" is a key that can be safely used as Python identifier (regex:
    /[a-z_][a-z_0-9]*/). A "reserved key" is a key that starts with '$' and then
    follows the same rules as safe keys (regex: /$[a-z_0-9]*/). A ValueBag may
    be accessed almost as a standard dict with string keys, but:

    * The object is read-only and hashable
    * All key/values are available using _keys(), _values(), and _items().
    * Only safe keys are shown in standard dict() methods such as keys(),
      values(), and items()
    * Only safe keys appear when using standard iterator (`for k in value_bag`)
      or parameter expansion (`**value_bag`).
    * Safe keys can be accessed as attributes (`value_bag.foo`).
    * The default value for missing keys is None
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    FLAG_KEY = re.compile(r"\$[a-z_0-9]*", re.IGNORECASE)
    SAFE_KEY = re.compile(r"[a-z_][a-z_0-9]*", re.IGNORECASE)
    VALID_KEY = re.compile(r"[a-z_$][a-z_0-9]*", re.IGNORECASE)

    def __init__(self, init: Mapping[Any, Any] | Iterable[tuple[Any, Any]] | None = None, **items: Any) -> None:
        if init and isinstance(init, ValueBag):
            super().__init__(init._items(), **items)
        elif init:
            super().__init__(init, **items)
        else:
            super().__init__(**items)

    def __str__(self) -> str:
        return "{{" + ", ".join(f"{k!r}: {self[k]!r}" for k in sorted(super().keys())) + "}}"

    def __repr__(self) -> str:
        return f"<{self.__class__.__module__}.{self.__class__.__name__} @ {hex(id(self))}>"

    def __setitem__(self, key: Any, value: Any) -> None:
        # super().__setitem__(key, value)
        raise NotImplementedError(f"{self!r} is read-only: can't set {key!r} to {value!r}")

    def __delitem__(self, key: Any) -> None:
        raise NotImplementedError(f"{self!r} is read-only: can't delete {key!r}")

    def __setattr__(self, key: str, value: Any) -> None:
        # super().__setitem__(key, value)
        raise NotImplementedError(f"{self!r} is read-only: can't set {key!r} to {value!r}")

    def __delattr__(self, key: str) -> None:
        # assert check_valid_types(key, str)
        # assert ValueBag.SAFE_KEY.fullmatch(key), \
        #     f"KeyError (paranoia check): invalid key: {key!r}"
        # del self[key]
        raise NotImplementedError(f"ValueBag is read-only: can't delete {key!r}")

    def __missing__(self, key: str) -> bool | None:
        if ValueBag.FLAG_KEY.fullmatch(key):
            return False
        else:
            return None

    # def __getitem__(self, key: str):
    #    assert check_valid_types(key, str)
    #    assert ValueBag.VALID_KEY.fullmatch(key), \
    #        f"{PARANOIA_VALUE_ERROR}: Invalid key: {key!r}"
    #    try:
    #        return super().__getitem__(key)
    #    except KeyError:
    #        return None

    def __getattr__(self, key: str) -> Any:
        assert check_valid_type(key, str)
        assert ValueBag.SAFE_KEY.fullmatch(key), f"{PARANOIA_VALUE_ERROR}: invalid key: {key!r}"
        return self[key]

    def __iter__(self) -> Iterator[Any]:
        return super().__iter__()

    def __or__(self, other: Mapping[Any, Any]) -> ValueBag:
        new = ValueBag(self._items())
        if isinstance(other, ValueBag):
            new.update(other._items())
        else:
            new.update(other.items())
        return new

    # (Any: as in dict.update, any mapping)
    def __ior__(self, other: Any) -> ValueBag:
        if isinstance(other, ValueBag):
            super().update(other._items())
        else:
            super().update(other.items())
        return self

    # returns a list, not a view as dict does, by design
    def keys(self) -> list[Any]:  # ty: ignore[incompatible-method-override]
        """Same as dict.keys(), but for safe keys only."""
        return [k for k in super().keys() if ValueBag.SAFE_KEY.fullmatch(k)]

    def values(self) -> list[Any]:  # ty: ignore[incompatible-method-override]
        """Same as dict.values(), but for safe keys only."""
        return [v for k, v in super().items() if ValueBag.SAFE_KEY.fullmatch(k)]

    def items(self) -> list[tuple[Any, Any]]:  # ty: ignore[incompatible-method-override]
        """Same as dict.items(), but for safe keys only."""
        return [(k, v) for k, v in super().items() if ValueBag.SAFE_KEY.fullmatch(k)]

    def _keys(self) -> KeysView[Any]:
        """Same as dict.keys()."""
        return super().keys()

    def _values(self) -> ValuesView[Any]:
        """Same as dict.values()."""
        return super().values()

    def _items(self) -> ItemsView[Any, Any]:
        """Same as dict.items()."""
        return super().items()

    # todo
    def __hash__(self) -> int:
        return hash(tuple(sorted(self.items())))
