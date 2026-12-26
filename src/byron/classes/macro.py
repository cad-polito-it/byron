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

__all__ = ["Macro", "MacroAlternative"]

import re
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from byron.classes.parameter import ParameterABC
from byron.classes.paranoid import Paranoid
from byron.classes.selement import SElement
from byron.classes.value_bag import USER_PARAMETER, ValueBag
from byron.global_symbols import PARANOIA_VALUE_ERROR
from byron.user_messages import check_valid_type

if TYPE_CHECKING:
    from byron.classes.node_reference import NodeReference


class Macro(SElement, Paranoid):
    """Base class for all the different Macros."""

    __slots__ = []  # Preventing the automatic creation of __dict__

    TEXT: str
    PARAMETERS: dict[str, type[ParameterABC]]
    EXTRA_PARAMETERS: dict[str, Any]
    SAFE_FORMAT: bool = False  # If True, use safe substitution that ignores unknown {placeholders}

    def __init__(self) -> None:
        super().__init__()

    # PEDANTIC
    def is_correct(self, nv: Any) -> bool:
        """Checks a NodeView against a macro."""
        return True
        # assert check_valid_type(nv, NodeView)
        # return all(
        #     nv.attributes[n].is_correct(nv.attributes[n].value)
        #     for n, p in self.PARAMETERS.items()
        # )

    @property
    def text(self) -> str:
        """The text of the macro, with the placeholders of its parameters."""
        return self.TEXT

    @property
    def parameter_types(self) -> dict[str, type[ParameterABC]]:
        """The types of the parameters of the macro, by name."""
        return self.PARAMETERS

    @property
    def shannon(self) -> list[int]:
        """The Shannon message of the macro."""
        return [hash(self.__class__)]

    def dump(self, parameters: ValueBag) -> str:
        """Dumps the macro, filling the placeholders with the parameters."""
        assert check_valid_type(parameters, ValueBag)

        if self.SAFE_FORMAT:
            # Use regex-based substitution to only replace valid parameter
            # placeholders. This avoids KeyError when text contains literal
            # braces (e.g., JSON content)
            # NOTE[GX]: fix L19, a placeholder with a conversion or a format
            # specification was left as it is (26-dec-2026)
            def replace_param(match: re.Match[str]) -> str:
                """Replaces a known placeholder, keeps other braces."""
                if match.group(1) in parameters:
                    try:
                        return match.group(0).format(**parameters)
                    # NOTE[GX]: Required for Python 3.13 compatibility
                    # (26-dec-2026)
                    except (TypeError, ValueError):
                        # Not a specification for this value, thus likely
                        # literal text, such as {v: "x"}
                        pass
                # Not a known parameter, return the original brace expression
                # unchanged
                return match.group(0)

            # Match {identifier}, where identifier is a valid Python
            # identifier, with an optional conversion (!r) and an optional
            # format specification (:#x) without nested braces
            pattern = r'\{([a-zA-Z_][a-zA-Z0-9_]*)(?:![rsa])?(?::[^{}]*)?\}'
            return re.sub(pattern, replace_param, self.text)
        else:
            # Standard Python str.format() - raises KeyError on unknown
            # placeholders
            return self.text.format(**parameters)

    @staticmethod
    def is_name_valid(name: str) -> bool:
        """Tells whether `name` is a valid name for a user parameter."""
        if not isinstance(name, str):
            return False
        return bool(USER_PARAMETER.fullmatch(name))


# NOTE[GX]: an alternative of macros is a macro, one node of the genome that
# takes one of several forms; it was a frame with a macro child (25-dec-2026)
class MacroAlternative(Macro):
    """Macro that takes the form of one of several macros.

    Classes are created by `byron.g.alternative`, or by `M1 | M2`. An
    instance holds its current form, an instance of one of `ALTERNATIVES`,
    and behaves like it: the text, the parameters and the checks are those
    of the form, and so are the extra parameters, added to its own. A form
    may be a `MacroAlternative` too, with a form of its own. The form is not
    set by the constructor: `byron.operators.graph_tools` draws it.

    Attributes
    ----------
    ALTERNATIVES : tuple[type[Macro], ...]
        The classes of the possible forms.
    OWN_EXTRA_PARAMETERS : dict
        The extra parameters of the alternative, whatever its form.
    form : Macro
        The current form.
    faces : list[Macro]
        The alternative, its form, the form of its form, and so on.
    form_path : list[int]
        The indexes of the current forms in `ALTERNATIVES`, level by level.
    """

    __slots__ = ['_form']  # Preventing the automatic creation of __dict__

    ALTERNATIVES: tuple[type[Macro], ...]
    OWN_EXTRA_PARAMETERS: dict[str, Any]

    _form: Macro | None

    def __init__(self) -> None:
        super().__init__()
        self._form = None

    @property
    def form(self) -> Macro:
        """The current form."""
        assert self._form is not None, f"{PARANOIA_VALUE_ERROR}: {self!r} has no form: expected one of its alternatives"
        return self._form

    @form.setter
    def form(self, new_form: Macro) -> None:
        assert type(new_form) in self.ALTERNATIVES, (
            f"{PARANOIA_VALUE_ERROR}: invalid form {new_form!r}: expected one of {self.ALTERNATIVES}"
        )
        self._form = new_form

    @property
    def faces(self) -> list[Macro]:
        """The alternative and its current forms, from the outermost."""
        form = self.form
        return [self, *(form.faces if isinstance(form, MacroAlternative) else [form])]

    @property
    def form_path(self) -> list[int]:
        """The indexes of the current forms, from the outermost."""
        levels = self.faces
        return [
            alternative.ALTERNATIVES.index(type(form))
            for alternative, form in zip(levels, levels[1:])
            if isinstance(alternative, MacroAlternative)
        ]

    @form_path.setter
    def form_path(self, path: Sequence[int]) -> None:
        index, *inner = path
        self.form = self.ALTERNATIVES[index]()
        if isinstance(self.form, MacroAlternative):
            self.form.form_path = inner

    # the attributes of a macro, which the factory sets in its class, depend
    # here on the form, thus on the instance
    @property
    def TEXT(self) -> str:
        """The text of the current form."""
        return self.form.TEXT

    @property
    def PARAMETERS(self) -> dict[str, type[ParameterABC]]:
        """The types of the parameters of the current form."""
        return self.form.PARAMETERS

    @property
    def EXTRA_PARAMETERS(self) -> dict[str, Any]:
        """The extra parameters: those of the form win over the others."""
        return self.OWN_EXTRA_PARAMETERS | self.form.EXTRA_PARAMETERS

    @property
    def SAFE_FORMAT(self) -> bool:
        """Whether the current form uses the safe substitution."""
        return self.form.SAFE_FORMAT

    @property
    def text(self) -> str:
        """The text of the current form, with its placeholders."""
        return self.form.text

    @property
    def shannon(self) -> list[int]:
        """The Shannon message of the alternative and of its form."""
        return [hash(self.__class__), *self.form.shannon]

    def is_valid(self, node: NodeReference | None = None) -> bool:
        """Runs the checks of the alternative and those of its form."""
        return super().is_valid(node) and self.form.is_valid(node)

    def dump(self, parameters: ValueBag) -> str:
        """Dumps the current form."""
        return self.form.dump(parameters)
