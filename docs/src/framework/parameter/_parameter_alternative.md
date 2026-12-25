# _parameter_alternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 25-Dec-2026 14:39:08 |
| **Commit** | [`f5cb4ca`](https://github.com/cad-polito-it/byron/commit/f5cb4ca7b3dc9e1badb1d80ceface7455c5d0ad5) *feat(framework)!: type alternatives by their members, add the + notation (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:27 |

## Overview

Returns the class of an alternative of parameters, a subclass of [`ParameterAlternative`](../../classes/parameter/ParameterAlternative.md), named after its forms. Used by [`alternative`](../framework/alternative.md), which casts the strings and rejects the options. As for frames, each call builds a new class: to use the same alternative in two macros, keep it in a variable.

`mutate(strength)`: with probability `strength`, it draws a form uniformly from the whole pool; if the form differs from the current one, a new parameter with a random value replaces it. In every other case the current parameter mutates with `strength`. With strength 1, as at the initialization, a form is always drawn. `change_form` always takes another form, and is used by [`parameter_alternative_mutation`](../../operators/mutations/parameter_alternative_mutation.md).

A form may be a local or a global reference (since 25-dec-2026): `local_reference() | global_reference(proc) | 'end'`. When such a form is replaced, its `LINK` edge is removed; a new one is fastened to the node of the alternative before it draws its target. If it has no legal target, the mutation raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md), and no other form is tried.

The frame parameters and the shared parameters cannot be a form, and fail a paranoia check: the genome looks for them only among the parameters of the macros. A choice between them is written as an alternative of macros. A whole alternative without references can be shared, with [`make_shared_parameter(P1 | P2)`](../shared/make_shared_parameter.md).

## Pseudocode

```text
assert no form is a frame parameter or a shared parameter         # [1]
T ← new class ParameterAlternative with ALTERNATIVES              # [2]
    _set_random_form(form): remove the edge of the old reference, if any   # [3]
        current ← new form, fastened to the node, mutated with 1  # [3]
    mutate(strength):                                             # [4]
        if no current form or rand() < strength:                  # [4]
            form ← random choice of ALTERNATIVES                  # [4]
            if no current form or form is not the current one:    # [4]
                _set_random_form(form); return                    # [4]
        current.mutate(strength)                                  # [5]
    change_form(): _set_random_form(random other form), or fail   # [6]
name T "Alternative[P1 | P2 | …]"; return T                       # [7]
```

## Implementation

```python
def _parameter_alternative(alternatives: tuple[type[ParameterABC], ...]) -> type[ParameterAlternative]:
    # [step 1]
    # NOTE[CC]: local and global references are accepted (25-dec-2026)
    assert not any(issubclass(a, (ParameterFrameABC, ParameterSharedABC)) for a in alternatives), (
        f"{PARANOIA_TYPE_ERROR}: frame or shared parameter in the alternative {alternatives!r}:"
        + " expected plain parameters, local references or global references"
        + " — write an alternative of macros, each with its parameter"
    )

    # [step 2]
    class T(ParameterAlternative):
        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES = alternatives

        # [step 3]
        def _set_random_form(self, form: type[ParameterABC]) -> None:
            if self.reference is not None:
                self.reference.value = None  # removes the edge to the target
            self._form = form()
            if self._node_reference is not None:
                self._form.fasten(self._node_reference)
            self._form.mutate(1.0)

        # [step 4]
        def mutate(self, strength: float = 1.0) -> None:
            current = self._form
            if current is None or rrandom.boolean(strength):
                form = rrandom.choice(alternatives)
                if current is None or form is not type(current):
                    self._set_random_form(form)
                    return
            # [step 5]
            current.mutate(strength)

        # [step 6]
        def change_form(self) -> None:
            others = [a for a in alternatives if a is not type(self._form)]
            if not others:
                raise ByronOperatorFailure("No other form for an alternative of parameters")
            self._set_random_form(rrandom.choice(others))

    # [step 7]
    T._patch_info(name='Alternative[' + ' | '.join(str(a) for a in alternatives) + ']')
    return T
```
