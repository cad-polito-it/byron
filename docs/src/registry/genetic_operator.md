# genetic_operator

| 🖌️ |  |
| --- | --- |
| **Source** | [`registry.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/registry.py) |
| **Code time** | 26-Dec-2026 12:23:50 |
| **Commit** | [`c9cb92a`](https://github.com/cad-polito-it/byron/commit/c9cb92acac92cc7d39938c257b11faf96a9b38e1) *feat(operators)!: abort no-op offspring and count outcomes per call* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 12:23:50 |

## Overview

A decorator factory that registers a function as a genetic operator, which creates individuals. `num_parents=None` makes an initializer (called before the first generation, with only the `top_frame`), 1 a mutation (parent and `strength`), 2 or more a crossover, 0 an operator with no parent that is called after the initialization with an empty individual. The wrapper counts the calls in a [`Statistics`](Statistics.md), never lets an exception through except those that are not [`ByronOperatorFailure`](../user_messages/exception/ByronOperatorFailure.md), and cleans the offspring (see the implementation). The operator aborts when the function returns `None` or `[]`, raises `ByronOperatorFailure`, or when no valid offspring different from its parents is left; the reasons of the aborts are counted in `abort_reasons`.

The wrapper is also decorated by `monitor.failure_rate`, tagged with `BYRON_TAG` and the type `genetic_operator`, and recorded in `GENETIC_OPERATORS`. In paranoia mode it asserts that parents are of the same class and have the same top frame, and that the strength is positive.

## Pseudocode

```text
assert num_parents is None ∨ num_parents ≥ 0                                           # [1]
decorator(func): wrapper(*args, **kwargs):                                             # [2]
    assert parents compatible, strength > 0                                            # [3]
    stats.calls ← stats.calls + 1                                                      # [4]
    try offspring ← func(...)                                                          # [5]
    on ByronOperatorFailure: count its reason; offspring ← []                          # [5]
    if offspring = None: offspring ← []; assert all are individuals                    # [5]
    for i ∈ offspring not finalized: discard useless components; reorder the genome    # [6]
    offspring ← valid ones                                                             # [7]
    offspring ← those with a fingerprint unlike every parent's                         # [8]
    brood ← Brood(|offspring|); each i gets a Lineage(wrapper, parents, brood)         # [9]
    finalize each i: from here on its genotype is final                                # [9]
    if offspring: stats.offspring += |offspring| else: stats.aborts += 1               # [10]
    return offspring
tag the wrapper, set num_parents, stats, abort_reasons; register it                    # [11]
```

## Implementation

```python
def genetic_operator(*, num_parents: int | None = 1) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    # [step 1]
    # paranoia only; 0 parents are allowed
    assert num_parents is None or check_value_range(num_parents, 0)

    def decorator(func: Any) -> Callable[..., Any]:
        # [step 2]
        @monitor.failure_rate
        @wraps(func)
        def wrapper(*args: Individual | FrameABC, **kwargs: Any) -> list[Individual]:
            # [step 3]
            # paranoia only
            assert all(i.__class__ == args[0].__class__ for i in args), ...
            assert all(not isinstance(i, Individual) or i.top_frame == args[0].top_frame for i in args), ...
            assert kwargs.get('strength', 1.0) > 0, ...

            # [step 4]
            wrapper.stats.calls += 1

            # [step 5]
            # only ByronOperatorFailure counts as an abort; any other
            # exception reaches the caller on purpose
            try:
                offspring = func(*args, **kwargs)
            except ByronOperatorFailure as failure:
                # NOTE[GX]: the reasons of the aborts, for the messages of
                # the callers that give up, e.g., simple_ea (22-dec-2026)
                wrapper.abort_reasons[str(failure) or "no reason given"] += 1
                offspring = list()
            else:
                if offspring is None:
                    offspring = []

            assert all(isinstance(i, Individual) for i in offspring), ...
            # an operator may return individuals that another one finalized
            for i in (i for i in offspring if not i.finalized):
                # [step 6]
                # NOTE[GX]: sort the children of every node by the `_order`
                # of their element, before the checks, so that an order the
                # grammar forbids is dropped like any other invalid offspring
                # (19-dec-2026)
                i.discard_useless_components()
                reorder(i.genome)
            # [step 7]
            offspring = [i for i in offspring if i.valid]
            # [step 8]
            # NOTE[GX]: an offspring identical to one of its parents is a
            # no-op, and is dropped like an invalid one (22-dec-2026)
            parents = [a for a in args if isinstance(a, Individual)]
            if parents and offspring:
                known = {p.fingerprint for p in parents}
                offspring = [i for i in offspring if i.fingerprint not in known]
            # [step 9]
            # NOTE[GX]: the offspring of a call share a brood, so that the call
            # counts one success or failure at most (22-dec-2026); the parents are
            # weak references
            brood = Brood(len(offspring))
            for i in offspring:
                i._lineage = Lineage(wrapper, tuple(weakref.proxy(a) for a in parents), brood)
                # NOTE[GX]: from here on the genotype is final (26-dec-2026)
                i.finalize()
            # [step 10]
            if offspring:
                wrapper.stats.offspring += len(offspring)
            else:
                wrapper.stats.aborts += 1
            return offspring

        # [step 11]
        wrapper._byron_ = BYRON_TAG
        wrapper.type = GENETIC_OPERATOR
        wrapper.num_parents = num_parents
        wrapper.stats = Statistics()
        wrapper.abort_reasons = Counter()

        GENETIC_OPERATORS[(func.__module__, func.__qualname__)] = wrapper
        return wrapper

    return decorator
```
