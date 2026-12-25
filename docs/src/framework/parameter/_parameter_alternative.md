# _parameter_alternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Returns the class of an alternative of parameters, a subclass of [`ParameterAlternative`](../../classes/parameter/ParameterAlternative.md), named after its forms. Used by [`alternative`](../framework/alternative.md), which casts the strings and rejects the options. As for frames, each call builds a new class: to use the same alternative in two macros, keep it in a variable.

`mutate(strength)`: with probability `strength`, it draws a form uniformly from the whole pool; if the form differs from the current one, a new parameter with a random value replaces it. In every other case the current parameter mutates with `strength`. With strength 1, as at the initialization, a form is always drawn. `change_form` always takes another form, and is used by [`parameter_alternative_mutation`](../../operators/mutations/parameter_alternative_mutation.md).

The references (structural parameters) and the shared parameters cannot be a form, and fail a paranoia check: they are tied to the genome of their node, which looks for them only among the parameters of the macros. A whole alternative can be shared, with [`make_shared_parameter(P1 | P2)`](../shared/make_shared_parameter.md); a choice between references is written as an alternative of macros.

## Pseudocode

```text
assert no form is a reference or a shared parameter               # [1]
T ← new class ParameterAlternative with ALTERNATIVES              # [2]
    _set_random_form(form): current ← new form, mutated with 1    # [3]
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
    assert not any(issubclass(a, (ParameterStructuralABC, ParameterSharedABC)) for a in alternatives), (
        f"{PARANOIA_TYPE_ERROR}: reference or shared parameter in the alternative {alternatives!r}:"
        + " expected parameters with a value of their own"
        + " — write an alternative of macros, each with its parameter"
    )

    # [step 2]
    class T(ParameterAlternative):
        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES = alternatives

        # [step 3]
        def _set_random_form(self, form: type[ParameterABC]) -> None:
            self._form = form()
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
