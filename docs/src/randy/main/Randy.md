# Randy

| 🖌️ |  |
| --- | --- |
| **Source** | [`randy/main.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/randy/main.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Safe, reproducible random numbers for EA applications: a thin wrapper of `random.Random` that counts its draws and, in paranoia mode, checks that nobody has touched the internal state between two calls. `byron.rrandom` is the global instance; every draw of Byron goes through it, so that a run is reproducible from its seed. The state (generator and number of calls) is saved in checkpoints by `to_json` and restored by `from_json`. The class has `__slots__`.

The draws that perturb a location (`random_float`, `random_int`, `choice`) take a `strength` in [0, 1]: 1 (or `None`) is a uniform draw and ignores `loc`, lower values give a Gaussian around `loc`, with a scale that grows with the strength, falling back to a uniform draw if the result is out of the range.

## \_\_init\_\_

Creates the generator from a seed (default 42), resets the call counter and, in paranoia mode, saves the state to check it later.

```python
def __init__(self, seed: Any = 42) -> None:
    self._generator = random.Random(seed)
    self._calls = 0
    assert self._save_state()
```

## \_\_str\_\_

Magic method.

## \_\_bool\_\_

Magic method: a fair `boolean()` draw, so that an instance is truthy half of the time.

## state

A property with a setter: the pair of the internal state of the generator and the number of calls. The setter restores both, and saves the state for the paranoia check.

```python
@property
def state(self) -> tuple[Any, int]:
    return self._generator.getstate(), self._calls


@state.setter
def state(self, state: tuple[Any, int]) -> None:
    self._generator.setstate(state[0])
    self._calls = state[1]
    assert self._save_state()
```

## to\_json

The state of the generator and the number of calls, as JSON-able data.

```python
def to_json(self) -> dict:
    generator, calls = self.state
    return {'generator': generator, 'calls': calls}
```

## from\_json

Restores the state saved by `to_json`; JSON gives lists where `random.Random` wants tuples, so the internal state is converted back. It raises [`SerializationError`](../../classes/jsonable/SerializationError.md) if the data is invalid.

### Pseudocode

```text
version, internal, gauss ← data.generator                           # [1]
state ← ((version, tuple(internal), gauss), data.calls)             # [2]
on KeyError, TypeError, ValueError: fail "invalid state"            # [3]
```

### Implementation

```python
def from_json(self, data: dict) -> None:
    try:
        # [step 1]
        version, internal, gauss = data['generator']
        # [step 2]
        self.state = ((version, tuple(internal), gauss), data['calls'])
    except (KeyError, TypeError, ValueError) as problem:
        # [step 3]
        raise SerializationError(f"Randy: invalid state: {problem}") from problem
```

## \_save\_state, \_check\_saved\_state

Paranoia helpers, called only in `assert`s: the first keeps a copy of the state and returns `True`; the second tells whether the state is still the saved one.

```python
def _save_state(self) -> bool:
    self._saved_state = self.state
    return True


def _check_saved_state(self) -> bool:
    return self._saved_state == self.state
```

## seed

Reseeds the generator and restarts the counter, as `__init__` does. In paranoia mode, outside notebooks, it warns with a hint if the seed is `None`, since the results will not be reproducible.

```python
def seed(self, seed: Any = None) -> None:
    assert (
        seed is not None
        or notebook_mode
        or syntax_warning_hint(
            "Random seed is None: results will not be reproducible (generally a bad idea when debugging)"
        )
    )
    self._generator = random.Random(seed)
    # NOTE[GX]: restart the counter, as __init__ does (15-dec-2026)
    self._calls = 0
    assert self._save_state()
```

## \_check\_parameters

A static method for `assert`s: checks that `a <= b`, the strength is in [0, 1], `loc` is in [a, b], and that a strength below 1 comes with a `loc`. Returns `True`.

```python
@staticmethod
def _check_parameters(a: Any, b: Any, *, loc: float | None = None, strength: float | None = None) -> bool:
    assert a <= b, f"{PARANOIA_VALUE_ERROR}: 'a' must precede 'b': found ({a}, {b})"
    # ... the strength in [0, 1], and loc in [a, b]
    if strength is None:
        strength = 1.0
    assert strength == 1.0 or loc is not None, ...
    return True
```

## \_strength\_to\_scale

A static method: the scale of the Gaussian for a strength, `sqrt(1 / (1 − strength) − 1)`, or 50 above 0.999, so that it never diverges.

```python
@staticmethod
def _strength_to_scale(strength: float) -> float:
    if strength > 0.999:
        return 50
    else:
        return math.sqrt(1 / (1 - strength) - 1)
```

## random\_float

A float in [a, b), obtained by perturbing `loc` by `strength`; a strength of `None` is 1.0, i.e., `loc` is ignored.

### Pseudocode

```text
assert state unchanged; assert parameters are valid                    # [1]
strength ← 1 if None                                                    # [2]
calls ← calls + 1                                                       # [3]
if loc = None ∨ strength = 1: val ← uniform in [a, b)                   # [4]
else: val ← loc + gauss(0, scale(strength) · (b − a)); if out of [a, b): uniform   # [5]
save the state (always); return val                                     # [6]
```

### Implementation

```python
def random_float(self, a=0, b=1, *, loc=None, strength=1.0) -> float:
    # [step 1]
    # paranoia only
    assert self._check_saved_state(), ...
    assert Randy._check_parameters(a, b, loc=loc, strength=strength)
    # [step 2]
    if strength is None:
        strength = 1.0
    # [step 3]
    self._calls += 1
    try:
        # [step 4]
        if loc is None or strength == 1.0:
            val = self._generator.random() * (b - a) + a
        else:
            # [step 5]
            # a draw out of the range is replaced by a uniform one
            scale = Randy._strength_to_scale(strength) * (b - a)
            offset = self._generator.gauss(0, scale)
            val = loc + offset
            if not a <= val < b:
                val = self._generator.random() * (b - a) + a
    finally:
        # [step 6]
        assert self._save_state()
    return val
```

## random\_int

An integer in [a, b), obtained by perturbing `loc` by `strength`, like `random_float` (with half the range as the scale of the Gaussian, rounded). It raises `ValueError` if the range is empty (`a == b`).

### Pseudocode

```text
assert state unchanged; assert parameters are valid                    # [1]
if a ≥ b: fail "empty range"                                            # [2]
strength ← 1 if None; calls ← calls + 1                                 # [3]
if loc = None ∨ strength = 1: val ← uniform integer in [a, b − 1]       # [4]
else: val ← loc + round(gauss(0, scale · (b − a) / 2)); if out of [a, b): uniform   # [5]
save the state (always); return val                                     # [6]
```

### Implementation

```python
def random_int(self, a: int, b: int, *, loc=None, strength=1.0) -> int:
    # [step 1]
    # paranoia only
    assert self._check_saved_state(), ...
    assert Randy._check_parameters(a, b, loc=loc, strength=strength)
    # [step 2]
    if a >= b:
        raise ValueError(f"empty range [{a}, {b}): expected a < b — there is no integer to draw")
    # [step 3]
    if strength is None:
        strength = 1.0
    self._calls += 1
    try:
        # [step 4]
        if loc is None or strength == 1.0:
            val = self._generator.randint(a, b - 1)
        else:
            # [step 5]
            scale = Randy._strength_to_scale(strength) * (b - a) / 2
            offset = round(self._generator.gauss(0, scale))
            val = loc + offset
            if not a <= val < b:
                val = self._generator.randint(a, b - 1)
    finally:
        # [step 6]
        assert self._save_state()
    return val
```

## normal

A normal draw, with mean `mu` and standard deviation `sigma` (in paranoia mode, `sigma >= 0`).

```python
def normal(self, mu: float = 0.0, sigma: float = 1.0) -> float:
    assert self._check_saved_state(), ...
    assert sigma >= 0, f"{PARANOIA_VALUE_ERROR}: invalid standard deviation {sigma}: expected a value ≥ 0"
    self._calls += 1
    try:
        val = self._generator.gauss(mu, sigma)
    finally:
        assert self._save_state()
    return val
```

## choice

A random element of a sequence, with the index drawn by `random_int(0, len(seq), loc, strength)`, so that `loc` and `strength` perturb the index.

```python
def choice(self, seq: Sequence[Any], loc: int | None = None, strength: float | None = None) -> Any:
    assert loc is None or strength == 1 or 0 <= loc < len(seq), f"{PARANOIA_VALUE_ERROR}: loc ({loc}) out of range"
    index = self.random_int(0, len(seq), loc=loc, strength=strength)
    return seq[index]
```

## boolean

A boolean that is true with probability `p_true` (or `1 - p_false`; 0.5 if neither is given), drawn with `random_float(0, 1)`: it always consumes one draw. In paranoia mode the probabilities are checked.

### Pseudocode

```text
assert p_true, p_false in [0, 1] and, if both, summing to 1       # [1]
if both None: p_true ← 0.5                                         # [2]
elif p_true = None: p_true ← 1 − p_false                           # [3]
return random_float(0, 1) < p_true                                 # [4]
```

### Implementation

```python
def boolean(self, p_true: float | None = None, p_false: float | None = None) -> bool:
    # [step 1]
    # paranoia only
    assert ..., f"{PARANOIA_VALUE_ERROR}: incorrect p_true/p_false: found {p_true}, {p_false}"
    # [step 2]
    if p_true is None and p_false is None:
        p_true = 0.5
    # [step 3]
    elif p_true is None and p_false is not None:
        p_true = 1 - p_false
    # [step 4]
    return self.random_float(0, 1) < p_true
```

## shuffle

Shuffles a mutable sequence in place with the generator, and returns `None`. It does not increment the call counter.

```python
def shuffle(self, seq: MutableSequence) -> None:
    assert self._check_saved_state(), ...
    self._generator.shuffle(seq)
    assert self._save_state()
```

## weighted\_choice

A random element of a sequence, with the probabilities in `p`: one `random_float()` draw `r`, then the first element whose cumulative probability reaches `r`. In paranoia mode it checks that the lengths agree and that `p` sums to 1. [`OperatorPicker`](../../ea/operator_picker/OperatorPicker.md) uses it to pick an operator.

```python
def weighted_choice(self, seq: Sequence[Any], p: Sequence[float]) -> Any:
    assert len(seq) == len(p), f"{PARANOIA_VALUE_ERROR}: different number of elements in seq and weights"
    assert math.isclose(sum(p), 1), f"{PARANOIA_VALUE_ERROR}: the weights sum to {sum(p)}: expected 1"
    r = self.random_float()
    return next(val for val, cp in ((v, sum(p[0 : i + 1])) for i, v in enumerate(seq)) if cp >= r)
```
