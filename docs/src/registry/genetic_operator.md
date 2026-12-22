# genetic_operator

Decorator (`@genetic_operator(num_parents=N)`), defined in `src/byron/registry.py`.

## Overview

Turns a plain function into a Byron genetic operator. `num_parents=None` declares an initializer, called with `top_frame`; `num_parents=0` an operator that needs no parent but runs after initialization, called with `strength` only; `num_parents=1` a mutation, called with `(parent, strength)`; `num_parents≥2` a crossover. The decorator tags the function so that the EAs can discover it, and wraps every call: it checks that the strength is positive, turns failures into an empty list and records their reasons, prunes the genome of the offspring, sorts the children of every node by `_order`, drops the invalid ones and those equal to a parent, records the lineage of the others and updates the operator statistics. Thanks to it, an operator only has to build its offspring: it doesn't need to check validity or no-ops, clean up the genome or count anything. A call has one of three outcomes: it **aborts** if no offspring is left, because the operator could not be activated (a `ByronOperatorFailure`, e.g., no compatible items) or because every offspring was invalid or equal to a parent; it **succeeds** if at least one offspring turns out better than all the parents; it **fails** if all the offspring turn out worse than all the parents. Successes and failures are decided later, when the offspring get their fitness, and initializers, which have no parents, never succeed nor fail.

## Pseudocode

```text
genetic_operator(num_parents)(func):
    assert num_parents is None or num_parents ≥ 0                     # (1)
    wrapper ← failure_rate(wraps(func)(call))                         # (2, 12)
    wrapper._byron_ ← BYRON_TAG;  wrapper.type ← GENETIC_OPERATOR     # (2)
    wrapper.num_parents ← num_parents;  wrapper.stats ← Statistics()  # (2)
    wrapper.abort_reasons ← Counter()                                 # (2)
    registry.GENETIC_OPERATORS[(module, qualified name of func)] ← wrapper  # (2)
    return wrapper

call(*args, **kwargs):
    assert all args have the same class and the same top_frame        # (3)
    assert kwargs.get('strength', 1) > 0                              # (3)
    stats.calls += 1                                                  # (4)
    try:
        offspring ← func(*args, **kwargs)                             # (5)
        if offspring is None: offspring ← []                          # (5)
    on ByronOperatorFailure f:
        abort_reasons[str(f)] += 1;  offspring ← []                   # (5)
    assert every element of offspring is an Individual                # (6)
    for i in offspring: i.discard_useless_components()                # (7)
    for i in offspring: reorder(i.genome)                             # (8)
    offspring ← [i ∈ offspring | i is valid]                          # (9)
    parents ← [a ∈ args | a is an Individual]                         # (10)
    offspring ← [i ∈ offspring | i.fingerprint ∉ fingerprints of parents]  # (10)
    brood ← Brood(len(offspring))                                     # (11)
    for i in offspring:
        i._lineage ← Lineage(wrapper, weak proxies of parents, brood) # (11)
    if offspring ≠ ∅: stats.offspring += len(offspring)               # (12)
    else: stats.aborts += 1                                           # (12)
    return offspring                                                  # (14)
```

## Steps

1. When the function is decorated, check that `num_parents` is `None` or at least 0. The check is an `assert`, so it runs only in paranoia mode. The EAs call an operator with `num_parents=0` with no positional argument, only with `strength` if it takes one.
2. Build the wrapper around the function (`functools.wraps` keeps its name and docstring), wrap it again with `monitor.failure_rate`, and tag it: `_byron_ = BYRON_TAG` and `type = GENETIC_OPERATOR` mark it as an operator (`get_byron_type`), `num_parents` tells the EAs how many parents to pass, `stats` holds a new `Statistics` record for this operator, and `abort_reasons` a `Counter` of the messages of its aborts, which checkpoints do not save. Finally, register the wrapper in `registry.GENETIC_OPERATORS`, under the module and the qualified name of the function, where `get_operators` finds it: the EAs use every registered operator, user-defined ones included (before 17-Dec-2026 they were never found, known bug H4).
3. At each call, in paranoia mode, check that all the positional arguments have the same class and that all the individuals among them share the same `top_frame`: individuals of different grammars can't be mated. The EAs call initializers with `top_frame=` as a keyword, so there are no positional arguments and the checks pass trivially. Also check that `strength`, if given, is positive: with 0 an operator would change nothing, and some could not even draw their changes (before 22-Dec-2026 `remove_macro_from_bunch` raised `ValueError`, known bug L14). A positional strength would fail the first check, so the EAs pass it as a keyword. Under `-O` none of these checks runs.
4. Increment `stats.calls`.
5. Call the operator. If it raises `ByronOperatorFailure` or returns `None`, the result is an empty list, meaning that the operator aborted; the message of the failure is counted in `abort_reasons`, so that a caller that gives up can say why, as `simple_ea` and `generate_individual` do. Any other exception is not caught: it reaches the caller on purpose, and `stats.aborts` is not incremented.
6. In paranoia mode, check that every element of the result is an `Individual`.
7. Prune the genome of each offspring (`discard_useless_components`): remove every weakly connected component that is not connected to `NODE_ZERO` through its first edge, normally the one to the body of the individual. Trees that a global reference hung from `NODE_ZERO` survive only if a `LINK` edge still connects them to the body. Nodes without any edge form components of their own and are removed as well.
8. Sort the children of every node of each offspring by the `_order` of their element (`reorder` in `src/byron/tools/graph.py`): children with an _order first, in increasing order, the others after, ties in their current order. The sort comes after the pruning, so no time is spent on trees about to be removed, and before the validity check, so that an order the grammar forbids, e.g., in a `FrameSequence` or around a local reference that points only one way, is dropped like any other invalid offspring. Without _order values in the grammar the genome is unchanged, and no random number is drawn. Added on 19-Dec-2026.
9. Drop the offspring that are not valid. `Individual.valid` runs the checks of every node of the genome (parameter values, bunch sizes, `max_instances`, and so on), so operators may return invalid individuals and leave the filtering to the wrapper. The pruning comes first, so that a tree about to be removed, such as the old tree of a frame parameter that got a new one, no longer counts, e.g., for `max_instances`; before 18-Dec-2026 the check came first, and in such a grammar no mutation of a frame parameter could succeed (known bug L32).
10. Drop the offspring equal to one of the parents, the positional arguments that are individuals: an offspring with the `fingerprint` of a parent encodes the same program, whatever the ids of its nodes, so the call changed nothing. Initializers have no parents, and keep their offspring. Since 22-Dec-2026; before, some operators checked their own no-ops, and others did not.
11. Record the lineage of each surviving offspring: the operator (the wrapper itself), the parents, stored as `weakref.proxy` objects so that the offspring don't keep their parents alive (the fitness setter skips the dead ones), and a `Brood` shared by all the offspring of the call, which lets the call count one success or failure at most. Before 17-Dec-2026 an initializer called positionally recorded its top frame as a parent (known bug M9).
12. Update the statistics: if some offspring survived, add their number to `stats.offspring`; otherwise increment `stats.aborts`.
13. On the way out, `monitor.failure_rate` records whether the call gave a result, that is, a non-empty list. When the number of calls of the operator reaches 100, 1,000, 10,000 and so on, and more than 90% of them aborted, it emits a `performance_warning`.
14. Return the surviving offspring; an empty list means that the operator aborted. Later, when the evaluator sets the fitness of an offspring, the fitness setter compares it with the fitness of the parents: the call counts one success, in `stats.successes`, when one of its offspring is better than every parent, and one failure, in `stats.failures`, when all of them are worse than every parent (see `Individual.fitness`). `OperatorPicker` (`src/byron/ea/operator_picker.py`) reads these counters to choose the operators: an abort trips its circuit breaker, the other outcomes feed its discounted UCB; `simple_ea` resets them when it starts a new run.
