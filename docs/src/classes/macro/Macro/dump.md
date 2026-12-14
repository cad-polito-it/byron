# Macro.dump

Method of `Macro`, defined in `/src/byron/classes/macro.py`.

## Overview

Renders the macro as text, replacing the placeholders of `TEXT` with the values in a `ValueBag` (the parameters of the node, the extra parameters and the options). With `SAFE_FORMAT`, placeholders whose name is not in the bag are left as they are, which allows literal braces in the text (e.g., JSON); otherwise `str.format` is used and unknown placeholders raise `KeyError`.

## Pseudocode

```text
assert parameters is a ValueBag                                       # (1)
if SAFE_FORMAT:                                                       # (2)
    replace each {identifier} in text with str(parameters[identifier]) if identifier ∈ parameters, else keep it  # (2)
    return the result                                                 # (2)
return text.format(**parameters)                                      # (3)
```

## Steps

1. In paranoia mode, check that `parameters` is a `ValueBag`.
2. With `SAFE_FORMAT`, replace with a regular expression every `{identifier}` (a Python identifier between braces) whose name is a key of the bag with `str()` of its value, and keep any other brace expression verbatim. Placeholders with a format specification or a conversion, such as `{v:#x}`, do not match and are left verbatim (PROBLEMS.md L19); attribute access such as `{_byron.python}` is not supported either.
3. Otherwise, call `str.format` with the bag unpacked: only its safe keys are passed, format specifications are honored, and an unknown placeholder raises `KeyError`.
