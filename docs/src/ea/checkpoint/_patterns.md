# _patterns

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/checkpoint.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/checkpoint.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the glob pattern and the regular expression that match the files of a checkpoint name. Each symbol matches anything, except the first `{generation}`, which matches its digits, possibly with separators (e.g., `{generation:,}`). The glob finds the candidates, the regular expression filters them and extracts the generation. Used by [`Checkpointer._existing`](Checkpointer.md).

## Pseudocode

```text
pattern, regex ← '', ''                                              # [1]
for (literal, field) ∈ parse(template):                              # [2]
    pattern += escape(literal); regex += escape(literal)             # [2]
    if field = None: continue                                        # [3]
    pattern += '*'                                                   # [4]
    if symbol(field) = generation ∧ not yet captured:                # [5]
        regex += digits as the named group `generation`              # [5]
    else: regex += '.*?'                                             # [6]
return pattern, compile(regex)                                       # [7]
```

## Implementation

```python
def _patterns(template: str) -> tuple[str, re.Pattern]:
    # [step 1]
    pattern, regex = '', ''
    for literal, field, _, _ in Formatter().parse(template):
        # [step 2]
        # the literal text matches itself, with its special characters escaped
        pattern += glob.escape(literal)
        regex += re.escape(literal)
        # [step 3]
        # the last piece of a template has no field
        if field is None:
            continue
        # [step 4]
        pattern += '*'
        # [step 5]
        # only the first {generation} is captured: a named group cannot repeat
        if _symbol(field) == 'generation' and '(?P<generation>' not in regex:
            regex += r'\s*(?P<generation>\d[\d,_]*)'
        # [step 6]
        else:
            regex += '.*?'
    # [step 7]
    return pattern, re.compile(regex)
```
