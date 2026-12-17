# make_shared_parameter

Factory function, defined in `src/byron/framework/shared.py`.

## Overview

Returns the class of a parameter whose value is shared by all its instances in a genome, such as a variable that several instructions read. Each genome keeps its own value, in the graph attribute `ATTRIBUTE_SHARED`: a `_SharedValue` per shared class, which wraps an instance of `parameter` and remembers its owner, the first instance bound to the genome. Only the owner changes the value; mutations of the others do nothing. Since the value lives in the genome, a clone (a deep copy) gets its own copy, and the parent never changes. Instances that are not in a genome share one value too, created by the factory. Before 17-Dec-2026 the value was shared by every individual in the process, and the instances had no key (known bug H3).

## Pseudocode

```text
U ← _SharedValue(parameter())                                   # (1)
class T(ParameterSharedABC):                                    # (2)
    WRAPPED ← parameter                                         # (2)
    __init__(): ParameterABC.__init__();  _shared ← None        # (3)
    bind(G):                                                    # (4)
        V ← G.graph[ATTRIBUTE_SHARED] (a new dict if missing)   # (4)
        if T ∉ V: V[T] ← _SharedValue(parameter())              # (4)
        _shared ← V[T];  if _shared.owner is None: _shared.owner ← self  # (4)
    holder: if _shared is None: _shared ← U, owned if U has no owner  # (5)
            return _shared                                      # (5)
    value: return holder.parameter.value                        # (6)
    value ← v: if is_owner: holder.parameter.value ← v          # (6)
    is_owner: return holder.owner is self                       # (6)
    mutate(s): if is_owner: holder.parameter.mutate(s)          # (6)
    is_correct(obj): return holder.parameter.is_correct(obj)    # (6)
name T 'Shared❬class name of the wrapped parameter❭'            # (7)
return T                                                        # (7)
```

## Steps

1. Create the value of the instances that are not in a genome, the "unbound" ones; it starts uninitialized.
2. Create a subclass of `ParameterSharedABC`, recording the wrapped class. The factory is not cached: each call creates a new class, with its own value.
3. An instance gets a key from the base initializer, and no value yet.
4. `bind` attaches the instance to the value of its class in a genome, creating the value the first time; the first instance bound owns it. It is called when the parameter enters a genome: by `_unroll_macro`, by `_copy_subtrees` (crossovers) and by `Individual.from_json`. The dictionary of the values is deep-copied with the genome, together with the instances, so a clone's instances share the clone's copy, and its owner is the copy of the owner.
5. An instance used before it is bound shares the unbound value, and owns it if it is the first one: this keeps the behavior of standalone instances, e.g. in the tutorials.
6. Reading the value returns the shared value; writing it, or mutating it, works only through the owner, and is silently ignored otherwise. Correctness is delegated to the wrapped instance.
7. Name the class after the wrapped class and return it. `initialize_subtree` skips the check that a parameter is uninitialized for shared parameters that are not owners: their value was set by the owner. If the owner leaves the genome (e.g., `remove_macro_from_bunch` removes its macro), the value is frozen, as no instance can change it any more.
