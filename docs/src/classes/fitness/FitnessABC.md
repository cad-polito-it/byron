# FitnessABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/fitness.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/fitness.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

The abstract base class of the fitness of a phenotype, which handles multiple formats (scalar, tuple) and redefines the relational operators to handle different types of optimization (maximization, minimization) and, to a limited extent, multi-objective optimization. Equalities (`==`, `!=`) are based on `is_distinguishable`; the single angular operators (`>`, `<`, `>=`, `<=`) on `is_fitter`, whose result may be randomized (not reproducible); the double ones (`>>`, `<<`) on `is_dominant`, whose result is stable and which by default is `is_fitter`. A subclass redefines only `is_fitter`, and optionally `is_distinguishable` and `is_dominant` (which must be changed if `is_fitter` is randomized); further sanity checks go in `check_comparable`, and `_decorate` changes the appearance. The classes of `byron.fitness` ([`Integer`](../../fitness/basic/Integer.md), [`Scalar`](../../fitness/basic/Scalar.md), [`Vector`](../../fitness/basic/Vector.md), …) derive from it, and [`reverse_fitness`](../../fitness/reverse/reverse_fitness.md) turns maximization into minimization.

## is\_fitter

An abstract method: tells whether the fitness is fitter than the other (the result may be accidental). The base implementation checks the comparability and delegates to the parent `__gt__`; the subclasses override it.

## is\_dominant

Tells whether the fitness dominates the other (the result is certain): by default, `is_fitter`.

## is\_distinguishable

Tells whether the differences from the other fitness are perceivable: it checks that the two are comparable and delegates to the parent `__ne__`.

## check\_comparable

Checks, in paranoia mode, that the two fitness values have the same class; always returns `True`, so that it can be used in an `assert`.

```python
def check_comparable(self, other: FitnessABC) -> bool:
    assert self.__class__ == other.__class__, (
        f"{PARANOIA_TYPE_ERROR}: Different Fitness types: {self.__class__} and {other.__class__}."
    )
    return True
```

## \_decorate

Represents the fitness value with a nice string: by default, the `str` of the parent class. Overridden by the subclasses.

## \_\_eq\_\_, \_\_ne\_\_

Magic methods: `not is_distinguishable(other)` and `is_distinguishable(other)`.

## \_\_gt\_\_, \_\_lt\_\_, \_\_ge\_\_, \_\_le\_\_

Magic methods: `self.is_fitter(other)`; `other.is_fitter(self)`; `not (self < other)`; `not (self > other)`.

## \_\_rshift\_\_, \_\_lshift\_\_

Magic methods: `self.is_dominant(other)` (`self >> other`) and `other.is_dominant(self)` (`self << other`). [`simple_ea`](../../ea/simple_ea/simple_ea.md) uses `best.fitness << population[0].fitness` to tell that the best improved.

## \_\_str\_\_

Magic method: the decorated value followed by `Ƒ`.

## \_\_repr\_\_

Magic method: the class and the address.

## \_\_hash\_\_

Magic method: the hash of the parent class.

## run\_paranoia\_checks

Checks the consistency of the fitness: there is nothing to check, so it always returns `True`, so that it can be used as `assert fitness.run_paranoia_checks()`. Subclasses may add their own checks.
