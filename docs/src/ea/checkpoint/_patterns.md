> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _patterns

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Returns the glob pattern and the regular expression that match the names of the checkpoints of a template, for `Checkpointer.latest`. Each replacement field becomes `*` in the pattern and a lazy `.*?` in the expression, except the first `{generation}`, which becomes a named group of digits, possibly with the separators of a format such as `{generation:,}`, and leading spaces for a padded one.

## Pseudocode

```text
pattern, regex ← '', ''                                                     # (1)
for (literal, field, …) in Formatter().parse(template):                     # (1)
    pattern += glob.escape(literal);  regex += re.escape(literal)           # (2)
    if field = None: continue                                               # (2)
    pattern += '*'                                                          # (3)
    regex += (?P<generation>…) if first generation field else '.*?'        # (3)
return pattern, compile(regex)                                              # (4)
```

## Steps

1. Parse the template as `str.format` does.
2. Copy each literal text, escaped for `glob` and for `re`.
3. Replace each field with a wildcard; capture the digits of the first `{generation}`.
4. Return the pattern and the compiled expression, meant for `fullmatch`.
