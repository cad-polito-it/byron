# genetic_operator

Decorator (`@genetic_operator(num_parents=N)`), defined in `src/byron/registry.py`.

## Overview

Turns a plain function into a Byron genetic operator. `num_parents=None` declares an initializer, called with `top_frame`; `num_parents=0` an operator that needs no parent but runs after initialization, called with `strength` only; `num_parents=1` a mutation, called with `(parent, strength)`; `num_parents≥2` a crossover. The decorator tags the function so that the EAs can discover it, and wraps every call: it turns failures into an empty list, prunes the genome of the offspring, sorts the children of every node by `_order`, drops the invalid ones, records the lineage of the valid ones and updates the operator statistics. Thanks to it, an operator only has to build its offspring: it doesn't need to check validity, clean up the genome or count anything.

## Pseudocode

```text
genetic_operator(num_parents)(func):
    assert num_parents is None or num_parents ≥ 0                     # (1)
    wrapper ← failure_rate(wraps(func)(call))                         # (2, 12)
    wrapper._byron_ ← BYRON_TAG;  wrapper.type ← GENETIC_OPERATOR     # (2)
    wrapper.num_parents ← num_parents;  wrapper.stats ← Statistics()  # (2)
    registry.GENETIC_OPERATORS[(module, qualified name of func)] ← wrapper  # (2)
    return wrapper

call(*args, **kwargs):
    assert all args have the same class and the same top_frame        # (3)
    stats.calls += 1                                                  # (4)
    try:
        offspring ← func(*args, **kwargs)                             # (5)
        if offspring is None: offspring ← []                          # (5)
    on ByronOperatorFailure: offspring ← []                           # (5)
    assert every element of offspring is an Individual                # (6)
    for i in offspring: i.discard_useless_components()                # (7)
    for i in offspring: reorder(i.genome)                             # (8)
    offspring ← [i ∈ offspring | i is valid]                          # (9)
    for i in offspring:
        i._lineage ← Lineage(wrapper, weak proxies of the individuals in args)  # (10)
    if offspring ≠ ∅: stats.offspring += len(offspring)               # (11)
    else: stats.aborts += 1                                           # (11)
    return offspring                                                  # (13)
```

## Steps

1. When the function is decorated, check that `num_parents` is `None` or at least 0. The check is an `assert`, so it runs only in paranoia mode. The EAs call an operator with `num_parents=0` with no positional argument, only with `strength` if it takes one.
2. Build the wrapper around the function (`functools.wraps` keeps its name and docstring), wrap it again with `monitor.failure_rate`, and tag it: `_byron_ = BYRON_TAG` and `type = GENETIC_OPERATOR` mark it as an operator (`get_byron_type`), `num_parents` tells the EAs how many parents to pass, and `stats` holds a new `Statistics` record for this operator. Finally, register the wrapper in `registry.GENETIC_OPERATORS`, under the module and the qualified name of the function, where `get_operators` finds it: the EAs use every registered operator, user-defined ones included (before 17-Dec-2026 they were never found, known bug H4).
3. At each call, in paranoia mode, check that all the positional arguments have the same class and that all the individuals among them share the same `top_frame`: individuals of different grammars can't be mated. The EAs call initializers with `top_frame=` as a keyword, so there are no positional arguments and the checks pass trivially.
4. Increment `stats.calls`.
5. Call the operator. If it raises `ByronOperatorFailure` or returns `None`, the result is an empty list, meaning that the operator aborted. Any other exception is not caught: it reaches the caller on purpose, and `stats.aborts` is not incremented.
6. In paranoia mode, check that every element of the result is an `Individual`.
7. Prune the genome of each offspring (`discard_useless_components`): remove every weakly connected component that is not connected to `NODE_ZERO` through its first edge, normally the one to the body of the individual. Trees that a global reference hung from `NODE_ZERO` survive only if a `LINK` edge still connects them to the body. Nodes without any edge form components of their own and are removed as well.
8. Sort the children of every node of each offspring by the `_order` of their element (`reorder` in `src/byron/tools/graph.py`): children with an _order first, in increasing order, the others after, ties in their current order. The sort comes after the pruning, so no time is spent on trees about to be removed, and before the validity check, so that an order the grammar forbids, e.g., in a `FrameSequence` or around a local reference that points only one way, is dropped like any other invalid offspring. Without _order values in the grammar the genome is unchanged, and no random number is drawn. Added on 19-Dec-2026.
9. Drop the offspring that are not valid. `Individual.valid` runs the checks of every node of the genome (parameter values, bunch sizes, `max_instances`, and so on), so operators may return invalid individuals and leave the filtering to the wrapper. The pruning comes first, so that a tree about to be removed, such as the old tree of a frame parameter that got a new one, no longer counts, e.g., for `max_instances`; before 18-Dec-2026 the check came first, and in such a grammar no mutation of a frame parameter could succeed (known bug L32).
10. Record the lineage of each surviving offspring: the operator (the wrapper itself) and the positional arguments that are individuals as parents, stored as `weakref.proxy` objects so that the offspring don't keep their parents alive (the fitness setter skips the dead ones). Before 17-Dec-2026 an initializer called positionally recorded its top frame as a parent (known bug M9).
11. Update the statistics: if some offspring survived, add their number to `stats.offspring`; otherwise increment `stats.aborts`.
12. On the way out, `monitor.failure_rate` records whether the call succeeded, that is, returned a non-empty list. When the number of calls of the operator reaches 100, 1,000, 10,000 and so on, and more than 90% of them failed, it emits a `performance_warning`.
13. Return the surviving offspring; an empty list means that the operator aborted. Later, when the evaluator sets the fitness of an offspring, the fitness setter compares it with the fitness of the parents and increments `stats.successes` if it is better than every parent, or `stats.failures` if it is worse than every parent (see `Individual.fitness`). `ea/estimator.py` reads these counters to choose the operators; `simple_ea` resets them when it starts a new run.
