# ParameterPicker.canonical

Static method of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

Gives the keys of a dictionary of values their canonical names, so that the Greek letters usual in the literature can be used as aliases: `μ` is `mu`, and `λ` is `lambda_`. The micro sign `µ` (U+00B5), which looks the same as the Greek letter `μ` (U+03BC), is accepted too, since the keys are NFKC-normalized, as Python does with identifiers. Any other key is kept as it is, so that the unknown names are still reported by the caller (`TypeError` from `ParameterPicker.__init__`, an assertion in paranoia mode from `from_json`). A value given twice, e.g., as both `mu` and `μ`, raises `TypeError`, since there is no way to know which one is meant. The dictionary given is not modified. `simple_ea` calls it on its argument `parameters`, and `from_json` on its data, so the aliases work in both.

## Pseudocode

```text
result ← {}                                                          # (1)
for key, value in data:                                              # (1)
    name ← _ALIASES[NFKC(key)] if NFKC(key) ∈ _ALIASES else key      # (2)
    if name ∈ result: raise TypeError                                # (3)
    result[name] ← value                                             # (4)
return result                                                        # (5)
```

## Steps

1. Build a new dictionary, leaving `data` untouched.
2. Normalize the key with NFKC (only if it is a string) and look it up in the aliases `{'μ': 'mu', 'λ': 'lambda_'}`; the keys that are not aliases keep their name.
3. Refuse a name that is already there: it was given twice, under its canonical name and an alias, or under two aliases (`μ` and `µ`).
4. Store the value under the canonical name.
5. Return the new dictionary.
