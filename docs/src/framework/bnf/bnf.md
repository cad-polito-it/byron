# bnf

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/bnf.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/bnf.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Creates the class of a frame that specifies one derivation rule in Backus normal form: `production` is a list of alternative sequences, each a list of frames or macros. The special frame [`SELF`](../../classes/readymade_frames/SELF.md) stands for the symbol being defined, so `bnf` is the only frame factory that allows recursive definitions. The keywords starting with `_` are extra parameters of the frame; any other keyword fails a paranoia check in [`alternative`](../framework/alternative.md).

`depth_limit` is the maximum number of instances of the frame nested in each other (20 by default): unrolling a deeper one fails with [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md), and the operator is retried or aborted. `None` sets no limit, and a recursive rule may then overflow the Python stack.

## Pseudocode

```text
assert depth_limit is ∅ or an int ≥ 1                          # [1]
for each expression in production:                             # [2]
    frame ← sequence(expression); name it "BNF:<name>#"        # [2]
root ← alternative(derivations, name, extra_parameters, kwargs)   # [3]
root.DEPTH_LIMIT ← depth_limit                                 # [3]
if no name: name root "BNF#"                                   # [4]
for each derivation of root: replace SELF by root              # [5]
return root                                                    # [6]
```

## Implementation

```python
def bnf(
    production: list[list[type[SElement] | MaybeMacro]],
    name: str | None = None,
    extra_parameters: dict | None = None,
    *,
    depth_limit: int | None = 20,
    **kwargs: Any,
) -> type[FrameABC]:
    # [step 1]
    assert depth_limit is None or (isinstance(depth_limit, int) and depth_limit >= 1), (
        f"{PARANOIA_VALUE_ERROR}: invalid depth limit {depth_limit!r}: expected an int >= 1 or None"
    )
    # [step 2]
    derivations = list()
    for expression in production:
        frame = sequence(expression)
        frame._patch_info(name='BNF:' + base_name(frame.BYRON_CLASS_NAME) + '#')
        derivations.append(frame)

    # [step 3]
    # (Any: the derivations are frames, so the alternative is a frame)
    root: Any = alternative(derivations, name=name, extra_parameters=extra_parameters, **kwargs)
    root.DEPTH_LIMIT = depth_limit
    # [step 4]
    if not name:
        root._patch_info(name="BNF#")

    # [step 5]
    # patch derivations to include a self reference
    for derivation in root.ALTERNATIVES:
        if SELF in derivation.SEQUENCE:
            derivation.SEQUENCE = tuple(f if f != SELF else root for f in derivation.SEQUENCE)

    # [step 6]
    return root
```
