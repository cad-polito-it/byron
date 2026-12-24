# parameter_mutation_global_reference

Mutation (`num_parents=1`, generated).

| | |
| --- | --- |
| Source | `operators/mutations.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Mutation (`num_parents=1`) that mutates one random global reference of a clone of the parent: it picks a parameter uniformly among the [`ParameterGlobalReferenceABC`](../../classes/parameter/ParameterGlobalReferenceABC.md) instances of the clone and calls its `mutate(strength)` once (see [`_parameter_mutation`](_parameter_mutation.md)). It aborts, with the reason "No ParameterGlobalReferenceABC parameter", if the individual has none, and also if the value did not change (the offspring equals the parent, and the wrapper drops it). A `mutate` that cannot change raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md), which aborts the call too. In a grammar without parameters of the kind, the [`OperatorPicker`](../../ea/operator_picker/OperatorPicker.md) of [`simple_ea`](../../ea/simple_ea/simple_ea.md) quarantines it after a few aborts in a row.

The operator has no source function: it is generated at the import of `src/byron/operators/mutations.py` by [`_register_parameter_mutations`](_register_parameter_mutations.md), with `_make_parameter_mutation(ParameterGlobalReferenceABC, 'parameter_mutation_global_reference')`, so the *Source* and the *Code last changed* above are those of the generator. See [`docs/operators.md`](../../../operators.md) for the list of the kinds.
