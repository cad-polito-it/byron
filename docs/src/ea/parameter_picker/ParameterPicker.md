# ParameterPicker

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/parameter_picker.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/parameter_picker.py) |
| **Code time** | 22-Dec-2026 16:26:30 |
| **Commit** | [`46e12cc`](https://github.com/cad-polito-it/byron/commit/46e12cc495d005f247c38c08bfeb4619d20ff111) *feat(ea)!: rename parameter_picker_init to parameters* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Gives the parameters of an EA, generation by generation: `mu` (the size of the population), `lambda_` (the operator calls of each generation that create something), `strength` (of the mutations), `tournament_size` and `max_generation`. [`simple_ea`](../simple_ea/simple_ea.md) asks the picker for each value when it needs it, and calls `update` at the end of each generation, so that a picker may adapt the values to the population. The picker is saved in the checkpoint with `to_json`, and `μ` and `λ` are valid aliases of `mu` and `lambda_`.

In this version only `strength` adapts, with the 1/5 success rule measured over the last `ERA` (10) generations; the other values, `max_generation` included, are constants. The arguments are checked by `assert`s, so in paranoia mode only.

## \_\_init\_\_

Creates the picker with the given values (defaults: `mu=10`, `lambda_=20`, `strength=0.5`, `tournament_size=2`, `max_generation=100`), validated by `from_json`. It also sets the statistics of the last generation, which are not part of the state.

### Pseudocode

```text
values ← {}                                                    # [1]
calls, aborts, successes ← 0, 0, 0                             # [2]
era ← empty deque(maxlen=ERA)                                  # [3]
from_json({mu, lambda_, strength, tournament_size, max_generation})   # [4]
```

### Implementation

```python
def __init__(self, *, mu=10, lambda_=20, strength=0.5, tournament_size=2, max_generation=100) -> None:
    # [step 1]
    self._values = dict()
    # [step 2]
    # the operator calls, aborts and successes of the last generation, see
    # `update`
    self.calls = 0
    self.aborts = 0
    self.successes = 0
    # [step 3]
    # the (successes, lambda_) of the last ERA generations, not part of
    # the state: a resumed run measures a new era
    self._era = deque(maxlen=ERA)
    # [step 4]
    # the validation lives in from_json
    self.from_json(
        {
            'mu': mu,
            'lambda_': lambda_,
            'strength': strength,
            'tournament_size': tournament_size,
            'max_generation': max_generation,
        }
    )
```

## canonical

A static method. Gives the keys of a dictionary their canonical names: the Greek letters `μ` and `λ` become `mu` and `lambda_`, as does `lambda` (the micro sign `µ` too, since keys are NFKC-normalized). Other keys are left as they are, so that the caller still reports unknown names. It raises `TypeError` if a value is given twice, e.g., as both `mu` and `μ`.

### Pseudocode

```text
result ← {}                                                             # [1]
for key, value ∈ data:                                                  # [2]
    name ← alias(NFKC(key)) if key is a str, else key                   # [2]
    if name ∈ result: fail "given twice"                                # [3]
    result[name] ← value                                                # [4]
return result                                                           # [5]
```

### Implementation

```python
@staticmethod
def canonical(data: dict) -> dict:
    # [step 1]
    result = dict()
    for key, value in data.items():
        # [step 2]
        name = _ALIASES.get(unicodedata.normalize('NFKC', key), key) if isinstance(key, str) else key
        # [step 3]
        if name in result:
            raise TypeError(
                f"Parameter {name!r} given twice: expected only one of its names"
                + " — hint: 'μ' is an alias of 'mu', and 'λ' and 'lambda' of 'lambda_'"
            )
        # [step 4]
        result[name] = value
    # [step 5]
    return result
```

## mu, lambda\_, strength, tournament\_size, max\_generation

Properties. Each returns its entry of the values: the size of the population; the operator calls of the generation that create something; the strength of the mutations; the number of contenders in a tournament; and the generation after which the run stops (`None` for no limit, 0 to stop right after the initialization).

```python
@property
def mu(self) -> int:
    return self._values['mu']


@property
def lambda_(self) -> int:
    return self._values['lambda_']


@property
def strength(self) -> float:
    return self._values['strength']


@property
def tournament_size(self) -> float:
    return self._values['tournament_size']


@property
def max_generation(self) -> int | None:
    return self._values['max_generation']
```

## update

Observes the generation that ends, to adapt the values. It keeps `calls`, `aborts` and `successes` (the operator calls it took to make `lambda_` of them work, how many aborted, and how many gave an offspring better than all its parents) as the statistics of the generation. Then it applies the 1/5 success rule to `strength` over the last `ERA` generations: once `ERA` are known, a success rate above a fifth grows the strength by 5%, up to 0.999; below it shrinks it by 5%, down to 0.001. A generation with no calls, e.g., the first, is not counted.

### Pseudocode

```text
calls, aborts, successes ← the given values                                  # [1]
if calls = 0: return                                                         # [2]
era.append((successes, lambda_))                                             # [3]
if |era| < ERA: return                                                       # [4]
rate ← Σ successes / Σ lambda_ over era                                      # [5]
if rate > 1/5: strength ← min(0.999, strength · 1.05)                        # [6]
elif rate < 1/5: strength ← max(0.001, strength / 1.05)                      # [7]
```

### Implementation

```python
def update(self, population: Population, *, calls: int = 0, aborts: int = 0, successes: int = 0) -> None:
    # [step 1]
    # NOTE[GX]: lambda_ counts the calls that work, so the aborted ones,
    # redrawn by the EA, would be lost; the picker keeps them (22-dec-2026)
    self.calls, self.aborts, self.successes = calls, aborts, successes
    # [step 2]
    # NOTE[GX]: the strength follows the 1/5 success rule, measured over
    # the last ERA generations, and only once they are known (22-dec-2026)
    if calls == 0:
        return
    # [step 3]
    self._era.append((successes, self.lambda_))
    # [step 4]
    if len(self._era) < ERA:
        return
    # [step 5]
    rate = sum(s for s, _ in self._era) / sum(n for _, n in self._era)
    # [step 6]
    if rate > _SUCCESS_RATE:
        self._values['strength'] = min(_STRENGTH_MAX, self.strength * _STRENGTH_STEP)
    # [step 7]
    elif rate < _SUCCESS_RATE:
        self._values['strength'] = max(_STRENGTH_MIN, self.strength / _STRENGTH_STEP)
```

## to\_json

The values, as JSON-able data (a copy).

```python
def to_json(self) -> dict:
    return dict(self._values)
```

## from\_json

Sets the values given and keeps the others, after canonicalizing the names. In paranoia mode it asserts that the names are known and that each value is in range (positive integers for `mu` and `lambda_`, `strength` in (0, 1], `max_generation` a non-negative integer or `None`, `tournament_size` at least 1).

### Pseudocode

```text
data ← canonical(data)                                              # [1]
assert keys(data) ⊆ PARAMETERS                                      # [2]
values ← values | data                                              # [3]
assert each value of values is in range                             # [4]
self.values ← values                                                # [5]
```

### Implementation

```python
def from_json(self, data: dict) -> None:
    # [step 1]
    data = self.canonical(data)
    # [step 2]
    assert set(data) <= set(_PARAMETERS), ...
    # [step 3]
    # the values given replace those already there
    values = self._values | data
    # [step 4]
    # one assert per parameter, each with a PARANOIA_VALUE_ERROR message, e.g.
    assert isinstance(values['mu'], int) and values['mu'] >= 1, (
        f"{PARANOIA_VALUE_ERROR}: invalid mu {values['mu']!r}: expected a positive integer"
    )
    # ... lambda_, strength, max_generation, tournament_size
    # [step 5]
    self._values = values
```
