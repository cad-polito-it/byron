# as_text

| 🖌️ |  |
| --- | --- |
| **Source** | [`show_element.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/show_element.py) |
| **Code time** | 26-Dec-2026 12:23:50 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 12:23:50 |

## Overview

Shows the text (phenotype) of an individual, of a random individual made from an element of the grammar, or of a parameter class. For a macro or frame class, a random individual is generated with a fixed `seed` (42 by default, the random state is saved and restored, so the run is not disturbed). For a parameter class, a macro that prints eight random values of it is built, with its class name as title. The individual is dumped in canonical form, as [`as_forest`](as_forest.md) and the evaluators do, so the text does not depend on the global counter of ids.

`$dump_node_info` follows the global options unless `node_info` is given. The header of node 0 is omitted. In a notebook the text is printed and `None` is returned; otherwise the text is returned. Any other kind of element raises `NotImplementedError`. A `TODO` in the module asks to give up after some 1,000 failures instead of warning about performance.

## Pseudocode

```text
if a ParameterABC class: macro printing 8 values; node_info ← ⊥; individual ← random(macro)   # [1]
elif an SElement class: individual ← random(element)                                         # [2]
elif an Individual: individual ← element                                                     # [3]
else raise NotImplementedError                                                               # [4]
individual ← canonic representation                                                          # [5]
parameters ← defaults | options | extra_parameters; $dump_node_info ← node_info if given     # [6]
omit node 0; dump; restore                                                                   # [7]
if notebook: print, return ∅ else return the text                                            # [8]
```

## Implementation

{% raw %}
```python
def as_text(
    element: Individual | type[SElement],
    *,
    seed: int | None = 42,
    node_info: bool | None = None,
    extra_parameters: dict | None = None,
) -> str | None:
    if isinstance(element, type) and issubclass(element, ParameterABC):
        # [step 1]
        # the name comes from the class; braces are doubled so that the text is
        # literal
        frame = macro(
            str(element).replace('{', '{{').replace('}', '}}')
            + '\n' + '• {p1}\n' + ... + '• {p8}\n',  # one line per p1 … p8
            p1=element, ..., p8=element,
        )
        node_info = False
        individual = _generate_random_individual(frame, seed=seed)
    elif isinstance(element, type) and issubclass(element, SElement):
        # [step 2]
        individual = _generate_random_individual(element, seed=seed)
    elif isinstance(element, Individual):
        # [step 3]
        individual = element
    else:
        # [step 4]
        raise NotImplementedError(f"{__name__}.as_text({element!r})")
    # [step 5]
    # NOTE[GX]: dump the canonical form: the raw ids come from a global counter
    # (20-dec-2026)
    individual = individual.canonic_representation
    # [step 6]
    if extra_parameters is None:
        extra_parameters = dict()
    parameters = DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | extra_parameters
    # NOTE[GX]: follow $dump_node_info unless node_info is given (20-dec-2026)
    if node_info is not None:
        parameters['$dump_node_info'] = node_info
    # [step 7]
    individual.genome.nodes[NODE_ZERO]['$omit_from_dump'] = True
    dump = individual.create_phenotype(parameters, real_nodes=True)
    del individual.genome.nodes[NODE_ZERO]['$omit_from_dump']
    # [step 8]
    if notebook_mode:
        print(dump)
        return None
    else:
        return dump
```
{% endraw %}
