# make_shared_parameter

Factory function, defined in `/src/byron/framework/shared.py`.

## Overview

Returns the class of a parameter whose value is shared: all its instances read the value of a single instance of `parameter`, created by the factory. Only the first instance created (the "owner") can change it; mutations of the others do nothing. The value is shared by every individual in the process, not within an individual, and clones of the owner can change it too (known bug H3). The instances skip the base initializer, so they have no key and cannot be hashed or compared.

## Pseudocode

```text
P ← parameter()                                                 # (1)
class T(ParameterSharedABC):                                    # (2)
    WRAPPED ← parameter                                         # (2)
    __init__():                                                 # (3)
        if P.key ∉ _parameters: _is_owner ← True;  _parameters += {P.key}  # (3)
        else: _is_owner ← False                                 # (3)
    value: return P.value                                       # (4)
    value ← v: if _is_owner: P.value ← v                        # (4)
    is_owner: return _is_owner                                  # (5)
    mutate(s): if is_owner: P.mutate(s)                         # (5)
    is_correct(obj): return P.is_correct(obj)                   # (6)
name T 'Shared❬class name of P❭'                                # (7)
return T                                                        # (7)
```

## Steps

1. Create the single instance of the wrapped parameter class that holds the shared value; it starts uninitialized.
2. Create a subclass of `ParameterSharedABC`, recording the wrapped class.
3. The first instance created registers the key of the shared instance in the module-level `_parameters` set and becomes the owner; all the others are not owners. The base initializer is not called.
4. Reading the value returns the shared value; writing it changes the shared value only through the owner, and is silently ignored otherwise.
5. `mutate` mutates the shared value only through the owner.
6. Correctness is delegated to the shared instance.
7. Name the class after the wrapped class and return it. `initialize_subtree` skips the check that a parameter is uninitialized for shared parameters that are not owners.
