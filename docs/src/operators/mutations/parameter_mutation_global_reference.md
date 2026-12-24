# parameter_mutation_global_reference

Mutation (`num_parents=1`, generated).

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Mutation (`num_parents=1`) that mutates one random global reference of a clone of the parent: it picks a parameter uniformly among the [`ParameterGlobalReferenceABC`](../../classes/parameter/ParameterGlobalReferenceABC.md) instances of the clone and calls its `mutate(strength)` once (see [`_parameter_mutation`](_parameter_mutation.md)). It aborts, with the reason "No ParameterGlobalReferenceABC parameter", if the individual has none, and also if the value did not change (the offspring equals the parent, and the wrapper drops it). A `mutate` that cannot change raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md), which aborts the call too. In a grammar without parameters of the kind, the [`OperatorPicker`](../../ea/operator_picker/OperatorPicker.md) of [`simple_ea`](../../ea/simple_ea/simple_ea.md) quarantines it after a few aborts in a row.

The operator has no source function: it is generated at the import of `src/byron/operators/mutations.py` by [`_register_parameter_mutations`](_register_parameter_mutations.md), with [`_make_parameter_mutation(ParameterGlobalReferenceABC, 'parameter_mutation_global_reference')`](_make_parameter_mutation.md), so the *Source*, the *Code time* and the *Commit* above are those of the generator. See [`docs/operators.md`](../../../operators.md) for the list of the kinds.
