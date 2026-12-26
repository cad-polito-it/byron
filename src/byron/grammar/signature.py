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

"""Signature of a grammar, to tell whether two grammars are the same.

The signature describes every element reachable from the top frame (frames,
macros and parameter classes, including the targets of global references and
forced parents). Elements are numbered in the order of a depth-first visit
from the top frame, and refer to each other by these numbers, never by their
`BYRON_CLASS_ID`, which depends on the order in which the classes were
created. Thus, the same grammar built again, in another process or in a
different order, has the same signature.
The digest is a SHA-256 of the canonical JSON form of the description.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['GrammarSignature', 'signature']

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from typing import Any

from byron.classes.frame import FrameABC, FrameAlternative, FrameBunch, FrameSequence, MacroBunch
from byron.classes.macro import Macro, MacroAlternative
from byron.classes.parameter import (
    ParameterABC,
    ParameterAlternative,
    ParameterArrayABC,
    ParameterFloatABC,
    ParameterFloatArrayABC,
    ParameterFrameABC,
    ParameterIntegerABC,
    ParameterSharedABC,
    ParameterStructuralABC,
)
from byron.classes.selement import SElement
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS, SE_DIRECTORY

SIGNATURE_FORMAT = 1
MAX_DIFF_LINES = 10


@dataclass(frozen=True, slots=True)
class GrammarSignature:
    """The signature of a grammar.

    Two signatures are equal when their digests are equal.

    Attributes
    ----------
    digest : str
        The SHA-256 of the canonical description, in hexadecimal.
    description : dict
        The canonical description: the format, the global extra parameters
        and the description of each element, by number.
    elements : tuple[type, ...]
        The element classes of the current process, by number; empty for a
        signature rebuilt from a saved description.
    """

    digest: str
    description: dict = field(compare=False, repr=False)
    elements: tuple[type, ...] = field(default=(), compare=False, repr=False)

    def __str__(self) -> str:
        return f"Grammar signature {self.digest[:12]}…"

    @staticmethod
    def from_description(description: dict) -> GrammarSignature:
        """Rebuilds a signature from a saved description."""
        return GrammarSignature(_digest(description), description)

    def diff(self, other: GrammarSignature) -> list[str]:
        """Lists the differences from this grammar to the other one.

        Parameters
        ----------
        other : GrammarSignature
            The other signature.

        Returns
        -------
        list[str]
            One readable line per difference; empty if the grammars are the
            same.
        """

        lines = list()
        mine, theirs = self.description['globals'], other.description['globals']
        for key in sorted(mine.keys() | theirs.keys()):
            if mine.get(key) != theirs.get(key):
                lines.append(f"global parameter {key!r}: {mine.get(key)!r} → {theirs.get(key)!r}")
        mine, theirs = self.description['elements'], other.description['elements']
        for i in range(max(len(mine), len(theirs))):
            if i >= len(theirs):
                lines.append(f"#{i} {_label(mine[i])}: removed")
            elif i >= len(mine):
                lines.append(f"#{i} {_label(theirs[i])}: added")
            elif mine[i]['kind'] != theirs[i]['kind']:
                lines.append(f"#{i}: {_label(mine[i])} → {_label(theirs[i])}")
            else:
                for key in sorted(mine[i].keys() | theirs[i].keys()):
                    if mine[i].get(key) != theirs[i].get(key):
                        lines.append(f"#{i} {_label(mine[i])}: {key} {mine[i].get(key)!r} → {theirs[i].get(key)!r}")
        return lines

    def summarize_diff(self, other: GrammarSignature) -> str:
        """Describes the differences in a few lines, for a warning."""
        lines = self.diff(other)
        if len(lines) > MAX_DIFF_LINES:
            lines = lines[:MAX_DIFF_LINES] + [f"… and {len(lines) - MAX_DIFF_LINES} more differences"]
        return '\n'.join(f"  {line}" for line in lines)


def signature(top_frame: type[SElement]) -> GrammarSignature:
    """Computes the signature of the grammar of a top frame.

    The grammar must be complete: changes made after creating individuals,
    such as `force_parent` or `add_node_check`, change the signature.

    Parameters
    ----------
    top_frame : type[SElement]
        The top frame of the grammar, or any other element.

    Returns
    -------
    GrammarSignature
        The signature of the grammar.
    """

    elements = _visit(top_frame)
    index = {id(e): i for i, e in enumerate(elements)}

    def ref(element: Any) -> int | str:
        """The number of an element, or the name of an unresolved one."""
        element = _resolve(element)
        return index[id(element)] if id(element) in index else str(element)

    description = {
        'format': SIGNATURE_FORMAT,
        'globals': _jsonable(DEFAULT_EXTRA_PARAMETERS),
        'elements': [_describe(e, ref) for e in elements],
    }
    return GrammarSignature(_digest(description), description, tuple(elements))


def _digest(description: dict) -> str:
    """Returns the SHA-256 of the canonical JSON form of a description."""
    canonical = json.dumps(description, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()


def _resolve(element: Any) -> Any:
    """Turns the name of an element into its class, if it exists."""
    if isinstance(element, str):
        return next((e for e in SE_DIRECTORY if e == element), element)
    return element


def _is_element(element: Any) -> bool:
    """Tells whether `element` is a structural element class."""
    return isinstance(element, type) and issubclass(element, SElement)


def _neighbors(element: type[SElement]) -> list[type[SElement]]:
    """Returns the elements an element refers to, in a fixed order."""
    neighbors = list()
    if issubclass(element, FrameSequence):
        neighbors += element.SEQUENCE
    elif issubclass(element, (FrameAlternative, MacroAlternative, ParameterAlternative)):
        neighbors += element.ALTERNATIVES
    elif issubclass(element, (MacroBunch, FrameBunch)):
        neighbors += dict.fromkeys(element.POOL)  # unique, in order
    if issubclass(element, Macro) and not issubclass(element, MacroAlternative):
        neighbors += [element.PARAMETERS[k] for k in sorted(element.PARAMETERS)]
    neighbors += [getattr(element, 'TARGET_FRAME', None), getattr(element, 'WRAPPED', None), element.FORCED_PARENT]
    return [n for n in map(_resolve, neighbors) if _is_element(n)]


def _visit(top_frame: type[SElement]) -> list[type[SElement]]:
    """Lists the elements reachable from the top frame, depth first."""
    elements, seen, stack = list(), set(), [top_frame]
    while stack:
        element = stack.pop()
        if id(element) in seen:
            continue
        seen.add(id(element))
        elements.append(element)
        stack.extend(reversed(_neighbors(element)))
    return elements


def _describe(element: type[SElement], ref: Callable[[Any], int | str]) -> dict:
    """Describes an element, referring to the others by number."""
    d: dict[str, Any] = dict()
    if issubclass(element, MacroAlternative):
        # before macros, as its attributes depend on the form of an instance
        d['kind'] = 'macro_alternative'
        d['alternatives'] = [ref(e) for e in element.ALTERNATIVES]
        d['max_instances'] = getattr(element, 'MAX_INSTANCES', None)
    elif issubclass(element, Macro):
        d['kind'] = 'macro'
        d['text'] = element.TEXT
        d['parameters'] = {k: ref(p) for k, p in sorted(element.PARAMETERS.items())}
        d['safe_format'] = element.SAFE_FORMAT
    elif issubclass(element, FrameSequence):
        d['kind'] = 'sequence'
        d['children'] = [ref(e) for e in element.SEQUENCE]
    elif issubclass(element, FrameAlternative):
        d['kind'] = 'alternative'
        d['alternatives'] = [ref(e) for e in element.ALTERNATIVES]
    elif issubclass(element, (MacroBunch, FrameBunch)):
        d['kind'] = 'macro_bunch' if issubclass(element, MacroBunch) else 'frame_bunch'
        d['pool'] = [ref(e) for e in element.POOL]
        d['size'] = list(element.SIZE)
        d['separator'] = element.SEPARATOR
    elif issubclass(element, ParameterStructuralABC) and hasattr(element, 'BACKWARD'):
        d['kind'] = 'local_reference'
        d['backward'], d['loop'], d['forward'] = element.BACKWARD, element.SELF_LOOP, element.FORWARD
    elif issubclass(element, ParameterFrameABC):
        # before global references, as it has a TARGET_FRAME too
        d['kind'] = 'frame_parameter'
        d['target'] = ref(element.TARGET_FRAME)
        d['creative_zeal'], d['strip'] = element.CREATIVE_ZEAL, _jsonable(element.STRIP)
    elif issubclass(element, ParameterStructuralABC) and hasattr(element, 'TARGET_FRAME'):
        d['kind'] = 'global_reference'
        d['target'] = ref(element.TARGET_FRAME)
        d['first_macro'], d['creative_zeal'] = element.FIRST_MACRO, element.CREATIVE_ZEAL
        # NOTE[GX]: the scope was missing, so two grammars that differed only
        # in it had the same signature; it is written only when given, so the
        # signatures of grammars without scopes do not change (20-dec-2026)
        scope = getattr(element, 'SCOPE', None)
        if scope is not None:
            d['scope'] = ref(scope) if isinstance(scope, type) else scope
    elif issubclass(element, ParameterSharedABC) and hasattr(element, 'WRAPPED'):
        d['kind'] = 'shared'
        d['wraps'] = ref(element.WRAPPED)
    elif issubclass(element, (ParameterIntegerABC, ParameterFloatABC)):
        # NOTE[GX]: integers and floats keep the kind 'numeric', so the
        # signatures of integers do not change; floats add sigma (22-dec-2026)
        d['kind'] = 'numeric'
        d['type'] = element.TYPE.__name__
        d['min'], d['max'] = element.MIN, element.MAX
        if issubclass(element, ParameterFloatABC):
            d['sigma'] = element.SIGMA
            # written only when not the default, to keep older signatures
            if element.BITS is not None:
                d['bits'] = element.BITS
            if element.INITIAL != element.DEFAULT_INITIAL:
                d['initial'] = _jsonable(element.INITIAL)
    elif issubclass(element, ParameterFloatArrayABC):
        d['kind'] = 'float_array'
        d['range'], d['length'], d['sep'] = list(element.RANGE), element.LENGTH, element.SEP
        d['sigma'] = element.SIGMA
    elif issubclass(element, ParameterArrayABC) and hasattr(element, 'DIGITS'):
        d['kind'] = 'array'
        d['symbols'], d['length'], d['sep'] = list(element.DIGITS), element.LENGTH, element.SEP
    elif issubclass(element, ParameterAlternative):
        # before choices, as it has ALTERNATIVES too
        d['kind'] = 'parameter_alternative'
        d['alternatives'] = [ref(e) for e in element.ALTERNATIVES]
    elif issubclass(element, ParameterABC) and hasattr(element, 'ALTERNATIVES'):
        d['kind'] = 'choice'
        d['alternatives'] = _jsonable(list(element.ALTERNATIVES))
    elif issubclass(element, ParameterABC) and hasattr(element, 'COUNTER'):
        d['kind'] = 'counter'
        # written only when not the default, as the scope of a reference
        if not element.NUMBERED_AT_DUMP:
            d['numbered_at_dump'] = False
    else:
        d['kind'] = 'custom'
        d['class'] = f'{element.__module__}.{element.__qualname__}'
    if issubclass(element, MacroAlternative):
        d['extra_parameters'] = _jsonable(element.OWN_EXTRA_PARAMETERS)
    elif issubclass(element, (Macro, FrameABC)):
        d['extra_parameters'] = _jsonable(getattr(element, 'EXTRA_PARAMETERS', dict()))
    if issubclass(element, FrameABC):
        d['max_instances'] = getattr(element, 'MAX_INSTANCES', None)
        # written only when given, as the scope of a reference
        if element.STRIP is not None:
            d['strip'] = _jsonable(element.STRIP)
    d['forced_parent'] = None if element.FORCED_PARENT is None else ref(element.FORCED_PARENT)
    d['checks'] = [_describe_callable(c) for c in element.NODE_CHECKS]
    if hasattr(element, 'SIGNATURE'):
        # a hook for user-defined elements: a JSON-able description
        d['signature'] = _jsonable(element.SIGNATURE)
    return d


def _describe_callable(function: Callable) -> Any:
    """Describes a function by its name, and a partial by its arguments too."""
    if isinstance(function, partial):
        return {'function': _describe_callable(function.func), 'keywords': _jsonable(function.keywords)}
    return f'{getattr(function, "__module__", "?")}.{getattr(function, "__qualname__", type(function).__qualname__)}'


def _jsonable(value: Any) -> Any:
    """Converts a value into an equivalent and deterministic JSON-able value."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted((_jsonable(v) for v in value), key=lambda v: json.dumps(v, sort_keys=True))
    if callable(value):
        return f'<{_describe_callable(value)}>'
    # no repr(): it may contain the memory address of the object
    return f'<{type(value).__qualname__}>'


def _label(description: dict) -> str:
    """A short, readable name for an element description."""
    if description['kind'] == 'macro':
        return f"macro {description['text']!r}"
    if description['kind'] == 'numeric':
        return f"{description['type']} [{description['min']}, {description['max']})"
    return description['kind'].replace('_', ' ')
