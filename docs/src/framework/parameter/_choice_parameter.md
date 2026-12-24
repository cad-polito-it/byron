# _choice_parameter

Function.

| | |
| --- | --- |
| Source | `framework/parameter.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Creates, and caches, the class of a choice parameter: one of a fixed tuple of alternatives, deriving from [`ParameterChoiceABC`](../../classes/parameter/ParameterChoiceABC.md) (it was [`ParameterABC`](../../classes/parameter/ParameterABC.md), 22-dec-2026) and named `Choice[a┊b┊c]`. The types of the alternatives are part of the cache key, as `typed` does not look inside tuples (fixed 17-dec-2026: `[1, 2]` and `[1.0, 2.0]` shared a class). A mutation at full strength draws uniformly; otherwise it draws near the current alternative, closer for a lower strength. Alternatives may be any hashable, so `to_json` saves the index of the value, and `from_json` an index out of range or missing raises [`SerializationError`](../../classes/jsonable/SerializationError.md). Used by [`choice_parameter`](choice_parameter.md).

## Pseudocode

```text
T ← new ParameterChoiceABC subclass with ALTERNATIVES, NUM_ALTERNATIVES   # [1]
to_json: {'index': index of the value or ∅}; from_json: alternatives[index]   # [2]
is_correct(obj): obj ∈ alternatives                                        # [3]
mutate(strength):                                                          # [4]
    if strength = 1: value ← random choice                                 # [4]
    else: value ← choice near index(value), by strength                    # [4]
name T "Choice[…]"; return T                                               # [5]
```

## Implementation

```python
@lru_cache(maxsize=None, typed=True)
def _choice_parameter(alternatives, types):
    # [step 1]
    class T(ParameterChoiceABC):  # NOTE[CC]: was ParameterABC (22-dec-2026)
        __slots__ = []  # Preventing the automatic creation of __dict__
        ALTERNATIVES: tuple[Hashable] = alternatives
        NUM_ALTERNATIVES: int = len(alternatives)

        def __init__(self) -> None:
            super().__init__()

        def to_json(self) -> dict:
            # [step 2]
            # the index of the value, as alternatives may be any hashable
            return {'index': None if self.value is None else alternatives.index(self.value)}

        def from_json(self, data: dict) -> None:
            try:
                self.value = None if data['index'] is None else alternatives[data['index']]
            except (KeyError, IndexError, TypeError) as problem:
                raise SerializationError(f"{T!r}: invalid index: {problem}") from problem

        def is_correct(self, obj: Any) -> bool:
            # [step 3]
            return obj in alternatives

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), (...)
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            # [step 4]
            if strength == 1.0:
                self.value = rrandom.choice(alternatives)
            else:
                self.value = rrandom.choice(alternatives, loc=alternatives.index(self._value), strength=strength)

    # [step 5]
    T._patch_info(name='Choice[' + '┊'.join(str(a) for a in alternatives) + ']')
    return T
```
