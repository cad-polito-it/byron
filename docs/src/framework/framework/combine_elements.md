# combine_elements

Function, defined in `src/byron/framework/framework.py`.

## Overview

Builds the frame of `left | right`, an alternative, or of `left - right`, a sequence: the operators of `SElementMeta` call it. Both operands must be frame-like (`_is_frame_like`): elements of a framework, strings, lists, tuples or sets; otherwise it returns `NotImplemented`, and Python goes on as usual, e.g., building the union type of `SElement | None`. Chains are flat: an operand of the same kind is spliced (`_operands`), so `A | B | C` is one alternative of three equally likely forms, and `A - B - C` one sequence of three. Python gives `-` precedence over `|`, so `A - B | C` is `(A - B) | C`. Added on 20-Dec-2026.

## Pseudocode

```text
if not (_is_frame_like(left) and _is_frame_like(right)): return NotImplemented  # (1)
E ← _operands(operator, left) + _operands(operator, right)                     # (2)
F ← alternative(E) if operator = '|' else sequence(E)                          # (3)
F.BYRON_OPERATOR ← (operator, F.BYRON_CLASS_ID)                                # (4)
return F                                                                        # (5)
```

## Steps

1. Give up on any operand that is not frame-like. The caller then falls back on `type.__or__` (a union type) or raises `TypeError`.
2. Collect the elements of the two operands, splicing those of the same kind: a set for `|`, a list or a tuple for `-`, and a frame built by the same operator that has kept its automatic id.
3. Build the frame with `alternative` or `sequence`, which cast the strings and the nested containers. Each step of a chain builds a frame, so `(A | B) | C` also leaves the frame of `A | B` in `SE_DIRECTORY`; it is never used, but it takes a class id.
4. Mark the frame with the operator and its id. `baptize` changes the id, so a named frame is no longer spliced; frames built with `alternative` or `sequence` are not marked, and never spliced.
5. Return the frame.
