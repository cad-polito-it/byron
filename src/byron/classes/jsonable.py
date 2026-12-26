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
# v1 / December 2026 / Claude Code (CC)

"""Objects that can be marshaled to JSON, and saved to a file.

A `Jsonable` object provides `to_json`, which marshals its state into JSON-able
data (dicts, lists, strings, numbers, booleans and None), and `from_json`,
which unmarshals that data into a freshly created object. Each one stores, or
reads, the internal parameters of the object, then calls the `to_json`, or
`from_json`, of the objects it holds, by composition. An override replaces the
inherited methods completely, without calling `super()`.

`save_json` and `load_json` work on any `Jsonable`, through its own `to_json`
and `from_json`, and wrap the low-level functions `save_status` and
`load_status`, the only ones that know the file format: JSON, compressed with
gzip when the name of the file ends with `.gz`. To use another format,
override `save_status`, `load_status` and `DEFAULT_FILENAME`, in a subclass
or in `Jsonable` itself; the marshaling of the classes does not change.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['Jsonable', 'SerializationError']

import gzip
import json
import os
from pathlib import Path
from typing import Any

from byron.user_messages import ByronError


class SerializationError(ByronError):
    """An object cannot be marshaled, or its data cannot be unmarshaled."""


class Jsonable:
    """An object whose state can be marshaled into JSON-able data.

    Subclasses define `to_json` and `from_json`; here, both raise
    `NotImplementedError`. `save_json` and `load_json` work on any subclass,
    and propagate that error with the name of the class and of the file. This
    is a plain class rather than an `ABC`, since the syntactic elements already
    have their own metaclass (`SElementMeta`).

    Attributes
    ----------
    DEFAULT_FILENAME : str
        The file used by `save_json` and `load_json` when no name is given.
    """

    __slots__ = ()

    DEFAULT_FILENAME = 'byron-status.json'

    def to_json(self) -> Any:
        """Marshals the state of the object into JSON-able data.

        Stores the internal parameters, then calls the `to_json` of the
        objects held.

        Raises
        ------
        NotImplementedError
            If the class does not define it.
        SerializationError
            If part of the state cannot be marshaled.
        """
        raise NotImplementedError(f"{type(self).__qualname__} does not define 'to_json'")

    def from_json(self, data: Any) -> None:
        """Unmarshals the data of `to_json` into this object.

        Reads the internal parameters, then calls the `from_json` of the
        objects held.

        Raises
        ------
        NotImplementedError
            If the class does not define it.
        SerializationError
            If the data cannot be unmarshaled.
        """
        raise NotImplementedError(f"{type(self).__qualname__} does not define 'from_json'")

    def save_json(self, filepath: str | Path | None = None) -> None:
        """Saves the data of `to_json` to a file, with `save_status`.

        Parameters
        ----------
        filepath : str or Path or None
            The name of the file; `DEFAULT_FILENAME` if None.

        Raises
        ------
        NotImplementedError
            If this object, or one it holds, does not define `to_json`.
        """
        filepath = self.DEFAULT_FILENAME if filepath is None else filepath
        try:
            data = self.to_json()
        except NotImplementedError as problem:
            raise NotImplementedError(f"Can't save {type(self).__qualname__} to {filepath}: {problem}") from problem
        self.save_status(filepath, data)

    def load_json(self, filepath: str | Path | None = None) -> None:
        """Restores the state saved by `save_json`, with `load_status`.

        Parameters
        ----------
        filepath : str or Path or None
            The name of the file; `DEFAULT_FILENAME` if None.

        Raises
        ------
        NotImplementedError
            If this object, or one it holds, does not define `from_json`.
        """
        filepath = self.DEFAULT_FILENAME if filepath is None else filepath
        data = self.load_status(filepath)
        try:
            self.from_json(data)
        except NotImplementedError as problem:
            raise NotImplementedError(f"Can't load {type(self).__qualname__} from {filepath}: {problem}") from problem

    @classmethod
    def save_status(cls, filepath: str | Path, data: Any) -> None:
        """Writes JSON-able data to a JSON file.

        The data is written to a temporary file first, renamed only when
        complete, so a failure never leaves a truncated file, nor replaces a
        good one. Override it, with `load_status`, to change the format.

        Parameters
        ----------
        filepath : str or Path
            The name of the file, compressed with gzip if it ends with `.gz`.
        data : Any
            The data.
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        temporary = filepath.with_name(filepath.name + '.tmp')
        try:
            with _open(temporary, 'w', compressed=_is_compressed(filepath)) as file:
                json.dump(data, file, ensure_ascii=False, indent=1)
            os.replace(temporary, filepath)
        finally:
            temporary.unlink(missing_ok=True)

    @classmethod
    def load_status(cls, filepath: str | Path) -> Any:
        """Reads the data written by `save_status`.

        Parameters
        ----------
        filepath : str or Path
            The name of the file, compressed with gzip if it ends with `.gz`.

        Returns
        -------
        Any
            The data.
        """
        filepath = Path(filepath)
        with _open(filepath, 'r', compressed=_is_compressed(filepath)) as file:
            return json.load(file)


def _is_compressed(filepath: Path) -> bool:
    """Checks whether a file is compressed, from its name."""
    return filepath.name.endswith('.gz')


def _open(filepath: Path, mode: str, *, compressed: bool) -> Any:  # (Any: a GzipFile or a text file, by compressed)
    """Opens a text file, possibly compressed with gzip."""
    if compressed:
        return gzip.open(filepath, mode + 't', encoding='utf-8')
    return open(filepath, mode, encoding='utf-8')
