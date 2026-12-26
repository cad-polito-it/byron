# bnf

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/bnf.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/bnf.py) |
| **Code time** | 26-Dec-2026 13:41:45 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 14:04:09 |

## Overview

Creates the class of a frame that specifies one derivation rule in Backus normal form: `production` is a list of alternative sequences, each a list of frames or macros. The special frame [`SELF`](../../classes/readymade_frames/SELF.md) stands for the symbol being defined, so `bnf` is the only frame factory that allows recursive definitions. The keywords starting with `_` are extra parameters of the frame; any other keyword fails a paranoia check in [`alternative`](../frame/alternative.md).

`depth_limit` is the maximum number of instances of the frame nested in each other (20 by default): unrolling a deeper one fails with [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md), and the operator is retried or aborted. `None` sets no limit, and a recursive rule may then overflow the Python stack.

`strip` tells how the text of the rule is written in the phenotype, with the same values as in [`frame_parameter`](../parameter_structural_global/frame_parameter.md). A token is the text of a macro.

| `strip` | Text of the rule |
| --- | --- |
| `True` (default), `' '` | the tokens joined with one space, e.g., `x + y * z`; any other run of whitespace becomes one space too |
| `''` | the tokens joined with nothing, e.g., `x+y*z` |
| `'sympy'` | the tokens joined with one space, then parsed and simplified by SymPy |
| a callable | the callable applied to the dump as it is, line ends included |
| `None`, `False` | the dump as it is, by default one token per line |

The whole text of the rule is then followed by its `_text_after_macro`, as the text of a macro is, except after a callable. Only the outermost instance is processed, not each `SELF` in it; see [`_dump_tree`](../../classes/individual/Individual.md) for the rules nested in other rules. The label of a macro of the rule that is the target of a reference stays inside the line: a rule that writes a list of statements needs `strip=None`. A `_text_*` parameter of the rule, such as `_text_after_macro`, still applies, but gives a friendly warning if `strip` is not `None`, as the two usually make no sense together.

## Pseudocode

```text
assert depth_limit is ∅ or an int ≥ 1                          # [1]
strip_ ← _normalize_strip(strip)                               # [2]
assert no _text_* parameter if strip_ ≠ ∅, or show a hint      # [2]
for each expression in production:                             # [3]
    frame ← sequence(expression); name it "BNF:<name>#"        # [3]
root ← alternative(derivations, name, extra_parameters, kwargs)   # [4]
root.DEPTH_LIMIT ← depth_limit; root.STRIP ← strip_            # [4]
if no name: name root "BNF#"                                   # [5]
for each derivation of root: replace SELF by root              # [6]
return root                                                    # [7]
```

## Implementation

```python
def bnf(
    production: list[list[type[SElement] | MaybeMacro]],
    name: str | None = None,
    extra_parameters: dict | None = None,
    *,
    depth_limit: int | None = 20,
    strip: bool | str | Callable[[str], str] | None = True,
    **kwargs: Any,
) -> type[FrameABC]:
    # [step 1]
    assert depth_limit is None or (isinstance(depth_limit, int) and depth_limit >= 1), (
        f"{PARANOIA_VALUE_ERROR}: invalid depth limit {depth_limit!r}: expected an int >= 1 or None"
    )
    # [step 2]
    # NOTE[GX]: the rule may strip its own text, and does by default, with no
    # need of a frame parameter (26-dec-2026)
    strip_ = _normalize_strip(strip)
    spacing = [k for k in (extra_parameters or dict()) | kwargs if k.startswith('_text_')]
    assert (
        strip_ is None
        or not spacing
        or syntax_warning_hint(
            f"BNF rule{f' {name!r}' if name else ''} sets {', '.join(spacing)}, but its text is also stripped (strip={strip!r}):"
            + " expected one or the other"
            + " — use strip='' to join the tokens with nothing, or strip=None to control the spacing yourself",
        )
    )
    # [step 3]
    derivations = list()
    for expression in production:
        frame = sequence(expression)
        frame._patch_info(name='BNF:' + base_name(frame.BYRON_CLASS_NAME) + '#')
        derivations.append(frame)

    # [step 4]
    # (Any: the derivations are frames, so the alternative is a frame)
    root: Any = alternative(derivations, name=name, extra_parameters=extra_parameters, **kwargs)
    root.DEPTH_LIMIT = depth_limit
    # a static method, or a function would be bound to the frame
    root.STRIP = staticmethod(strip_) if callable(strip_) else strip_
    # [step 5]
    if not name:
        root._patch_info(name="BNF#")

    # [step 6]
    # patch derivations to include a self reference
    for derivation in root.ALTERNATIVES:
        if SELF in derivation.SEQUENCE:
            derivation.SEQUENCE = tuple(f if f != SELF else root for f in derivation.SEQUENCE)

    # [step 7]
    return root
```
