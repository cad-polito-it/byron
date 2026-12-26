# _describe

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/signature.py) |
| **Code time** | 26-Dec-2026 13:41:09 |
| **Commit** | [`a9b88ab`](https://github.com/cad-polito-it/byron/commit/a9b88ab9e9d4e497750d848bd2bc121c453d2dc6) *feat(parameters)!: split numeric parameters into integer and float (plus uncommitted changes)* *(plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 14:04:09 |

## Overview

Describes an element as a JSON-able dict, referring to the other elements by number (through `ref`). The kind is one of [`macro`](../macro/macro.md) (text, parameters, `safe_format`), [`sequence`](../frame/sequence.md), [`alternative`](../frame/alternative.md) (an alternative of frames), `macro_alternative` (with its own extra parameters and `max_instances`; tested before macros, as the text and the parameters depend on the form of an instance), `parameter_alternative` (tested before choices, as it has `ALTERNATIVES` too), `macro_bunch` and `frame_bunch` (pool, size, separator), [`local_reference`](../parameter_structural_local/local_reference.md), [`frame_parameter`](../parameter_structural_global/frame_parameter.md) (tested before global references, as it has a `TARGET_FRAME` too), [`global_reference`](../parameter_structural_global/global_reference.md) (target, `first_macro`, zeal, and the scope only when given, so signatures of grammars without scopes do not change, 20-dec-2026), `shared`, `numeric` (integers and floats keep one kind, so integer signatures do not change; floats add sigma, 22-dec-2026), `float_array`, `array`, `choice`, `counter` (with `numbered_at_dump` only when false, 26-dec-2026) and `custom` (the class name). Macros and frames add their extra parameters; frames add `max_instances`, and `strip` only when it is not `None`, as in a [`bnf`](../bnf/bnf.md) by default (26-dec-2026); every element adds its forced parent and the descriptions of its node checks, and a hook `SIGNATURE` of a user-defined element is included. Used by [`signature`](signature.md).

## Pseudocode

```text
kind and kind-specific fields, by the type of the element (first match wins)     # [1]
if Macro or FrameABC: extra_parameters; if FrameABC: max_instances, strip        # [2]
forced_parent ← ref or ∅; checks ← [_describe_callable(c) for c in NODE_CHECKS]  # [3]
if the element has SIGNATURE: include it                                         # [4]
return d                                                                         # [5]
```

## Implementation

```python
def _describe(element: type[SElement], ref: Callable[[Any], int | str]) -> dict:
    d: dict[str, Any] = dict()
    # [step 1]
    if issubclass(element, MacroAlternative):
        # before macros, as its attributes depend on the form of an instance
        d['kind'] = 'macro_alternative'
        d['alternatives'] = [ref(e) for e in element.ALTERNATIVES]
        d['max_instances'] = getattr(element, 'MAX_INSTANCES', None)
    elif issubclass(element, Macro):
        d['kind'] = 'macro'
        d['text'] = element.TEXT
        d['parameters'] = {k: ref(p) for k, p in sorted(element.PARAMETERS.items())}
        d['safe_format'] = element.SAFE_FORMAT
    elif issubclass(element, FrameSequence):
        d['kind'] = 'sequence'
        d['children'] = [ref(e) for e in element.SEQUENCE]
    elif issubclass(element, FrameAlternative):
        d['kind'] = 'alternative'
        d['alternatives'] = [ref(e) for e in element.ALTERNATIVES]
    elif issubclass(element, (MacroBunch, FrameBunch)):
        d['kind'] = 'macro_bunch' if issubclass(element, MacroBunch) else 'frame_bunch'
        d['pool'] = [ref(e) for e in element.POOL]
        d['size'] = list(element.SIZE)
        d['separator'] = element.SEPARATOR
    elif issubclass(element, ParameterStructuralABC) and hasattr(element, 'BACKWARD'):
        d['kind'] = 'local_reference'
        d['backward'], d['loop'], d['forward'] = element.BACKWARD, element.SELF_LOOP, element.FORWARD
    elif issubclass(element, ParameterFrameABC):
        # before global references, as it has a TARGET_FRAME too
        d['kind'] = 'frame_parameter'
        d['target'] = ref(element.TARGET_FRAME)
        d['creative_zeal'], d['strip'] = element.CREATIVE_ZEAL, _jsonable(element.STRIP)
    elif issubclass(element, ParameterStructuralABC) and hasattr(element, 'TARGET_FRAME'):
        d['kind'] = 'global_reference'
        d['target'] = ref(element.TARGET_FRAME)
        d['first_macro'], d['creative_zeal'] = element.FIRST_MACRO, element.CREATIVE_ZEAL
        # NOTE[GX]: the scope was missing, so two grammars that differed only
        # in it had the same signature; it is written only when given, so the
        # signatures of grammars without scopes do not change (20-dec-2026)
        scope = getattr(element, 'SCOPE', None)
        if scope is not None:
            d['scope'] = ref(scope) if isinstance(scope, type) else scope
    elif issubclass(element, ParameterSharedABC) and hasattr(element, 'WRAPPED'):
        d['kind'] = 'shared'
        d['wraps'] = ref(element.WRAPPED)
    elif issubclass(element, (ParameterIntegerABC, ParameterFloatABC)):
        # NOTE[GX]: integers and floats keep the kind 'numeric', so the
        # signatures of integers do not change; floats add sigma (22-dec-2026)
        d['kind'] = 'numeric'
        d['type'] = element.TYPE.__name__
        d['min'], d['max'] = element.MIN, element.MAX
        if issubclass(element, ParameterFloatABC):
            d['sigma'] = element.SIGMA
            if element.BITS is not None:
                d['bits'] = element.BITS
            if element.INITIAL != element.DEFAULT_INITIAL:
                d['initial'] = _jsonable(element.INITIAL)
    elif issubclass(element, ParameterFloatArrayABC):
        d['kind'] = 'float_array'
        d['range'], d['length'], d['sep'] = list(element.RANGE), element.LENGTH, element.SEP
        d['sigma'] = element.SIGMA
    elif issubclass(element, ParameterArrayABC) and hasattr(element, 'DIGITS'):
        d['kind'] = 'array'
        d['symbols'], d['length'], d['sep'] = list(element.DIGITS), element.LENGTH, element.SEP
    elif issubclass(element, ParameterAlternative):
        # before choices, as it has ALTERNATIVES too
        d['kind'] = 'parameter_alternative'
        d['alternatives'] = [ref(e) for e in element.ALTERNATIVES]
    elif issubclass(element, ParameterABC) and hasattr(element, 'ALTERNATIVES'):
        d['kind'] = 'choice'
        d['alternatives'] = _jsonable(list(element.ALTERNATIVES))
    elif issubclass(element, ParameterABC) and hasattr(element, 'COUNTER'):
        d['kind'] = 'counter'
        if not element.NUMBERED_AT_DUMP:
            d['numbered_at_dump'] = False
    else:
        d['kind'] = 'custom'
        d['class'] = f'{element.__module__}.{element.__qualname__}'
    # [step 2]
    if issubclass(element, MacroAlternative):
        d['extra_parameters'] = _jsonable(element.OWN_EXTRA_PARAMETERS)
    elif issubclass(element, (Macro, FrameABC)):
        d['extra_parameters'] = _jsonable(getattr(element, 'EXTRA_PARAMETERS', dict()))
    if issubclass(element, FrameABC):
        d['max_instances'] = getattr(element, 'MAX_INSTANCES', None)
        # written only when given, as the scope of a reference
        if element.STRIP is not None:
            d['strip'] = _jsonable(element.STRIP)
    # [step 3]
    d['forced_parent'] = None if element.FORCED_PARENT is None else ref(element.FORCED_PARENT)
    d['checks'] = [_describe_callable(c) for c in element.NODE_CHECKS]
    # [step 4]
    if hasattr(element, 'SIGNATURE'):
        # a hook for user-defined elements: a JSON-able description
        d['signature'] = _jsonable(element.SIGNATURE)
    # [step 5]
    return d
```
