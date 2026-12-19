> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# syntax_warning_hint

Function, defined in `src/byron/user_messages/messaging.py`.

## Overview

Emits a friendly suggestion (`ByronFriendlyWarning`) about a likely mistake in the grammar, such as a half-open range of one value, followed by a note on how to silence the suggestions with a warnings filter: `warnings.filterwarnings('ignore', category=byron.ByronFriendlyWarning)`. Suggestions are shown whenever the code is not running under a test, whatever the level of the logger. Each hint is shown once per location, and the note once. It returns `True`, so it can be used inside `assert`, i.e., only in paranoia mode.

## Pseudocode

```text
if not test_mode:                                                               # (1)
    warnings.warn(_indent_msg(message), ByronFriendlyWarning, stacklevel = 3 + offset)  # (2)
    if not notebook_mode: warnings.warn(how to silence the suggestions, ByronFriendlyWarning)  # (3)
return True                                                                     # (4)
```

## Steps

1. Do nothing under a test.
2. Emit the hint, attributed to the user's code.
3. Outside a notebook, add the note on how to silence the suggestions with a warnings filter.
4. Return `True`.
