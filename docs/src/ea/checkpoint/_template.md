> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _template

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Returns the name of a checkpoint as a string, a template that may still contain symbols such as `{generation}`, after checking it with `_check_template`. A missing name falls back to the global option `$checkpoint_file`, and to `checkpoint_{generation}.json` when that option is `None` (as in the test suite), so that `save_checkpoint` and `load_checkpoint` work even when the EAs save no checkpoints.

## Pseudocode

```text
template ← str(filename, or DEFAULT_OPTIONS.$checkpoint_file or DEFAULT_CHECKPOINT_FILE if None)  # (1)
_check_template(template)                                                                        # (2)
return template                                                                                  # (3)
```

## Steps

1. Without a name, use the global option, or `DEFAULT_CHECKPOINT_FILE` (`checkpoint_{generation}.json`) if the option is `None`; make it a string.
2. Check that it is a well-formed template of known symbols, raising `ByronError` otherwise.
3. Return it, the template used by the callers.
