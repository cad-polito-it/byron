# _global_reference

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter_structural_global.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Creates, and caches, the class of a global reference: a structural parameter ([`ParameterGlobalReferenceABC`](../../classes/parameter/ParameterGlobalReferenceABC.md), it was [`ParameterStructuralABC`](../../classes/parameter/ParameterStructuralABC.md), 22-dec-2026) that targets a macro, or the first macro of an instance of a frame, anywhere in the genome. The cache is typed, so zeal `1` and `1.0` get different classes (fixed 17-dec-2026). The class is named `GlobalReference[target @scope]`. Used by [`global_reference`](global_reference.md).

The class has three parts. `_first_macro` resolves the default of `first_macro` at use, since a name may be defined after the reference: true for a frame, meaningless for a macro. `_scope_instance` finds the enclosing frame that bounds the targets, if there is a scope: an integer counts the frames from the nearest (0), and stops at the outermost; a name or a class picks the nearest frame of that class, and [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) is raised if there is none. `get_potential_targets` lists the legal targets: the macros of the target frame (those inside the scope; only the first macro of each instance, by preorder, if `first_macro`, a fix of 21-dec-2026).

`mutate` picks a new target (the strength is not meaningful). The current target is removed from the options, so the mutation changes something; with no other option and no zeal it raises `ByronOperatorFailure`, but only if the reference already had a value: a reference with no value yet and no target still creates one, even with no zeal, so that the individual gets the target it needs (M17). The *creative zeal* then adds creation slots (an integer) or forces a creation with that probability (a float); a creation of a macro goes in a bunch that can hold it ([`_host_nodes`](_host_nodes.md), [`_add_to_bunch`](_add_to_bunch.md)); a creation of a frame grows a bunch of the frame if `first_macro` is off, or hangs a new tree from `NODE_ZERO` (never when scoped). If no target is found it raises `ByronOperatorFailure`. At the end, trees no longer connected to `NODE_ZERO` are removed in sorted order (fixed 18-dec-2026).

## Pseudocode

```text
mutate(strength):
    assert fastened; macro ← _macro_target(target)                                  # [1]
    potential ← get_potential_targets(); existing ← set(potential)                  # [2]
    if value ∈ potential: remove it; if none is left and zeal = 0: fail             # [3]
    if none and zeal > 0: potential ← [∅]                                           # [4]
    elif zeal is an int: add `zeal` creation slots (∅)                              # [4]
    elif random < zeal: potential ← [∅]                                             # [4]
    target ← random choice of potential, or ∅                                       # [5]
    if target = ∅ and target is a macro: add it to a random host bunch              # [6]
    elif target = ∅:                                                                # [7]
        growable ← ∅ if first_macro else growable bunches of the target (in scope)  # [7]
        if growable ≠ ∅: add a random macro of its POOL to a random one             # [7]
        elif scoped: nothing                                                        # [7]
        else: new tree from NODE_ZERO; choose among the new targets                 # [7]
    if target = ∅: fail                                                             # [8]
    value ← target; remove the components not connected to NODE_ZERO                # [9]
```

## Implementation

```python
@lru_cache(maxsize=None, typed=True)  # NOTE[CC]: fix, zeal 1 was 1.0 (17-dec-2026)
def _global_reference(*, target_name=None, target_frame=None, first_macro=None, creative_zeal=1, scope=None):
    class T(ParameterGlobalReferenceABC):  # NOTE[CC]: was ParameterStructuralABC (22-dec-2026)
        __slots__ = ["_target_frame"]
        TARGET_FRAME = target_frame
        FIRST_MACRO = first_macro
        CREATIVE_ZEAL = creative_zeal
        SCOPE = scope

        def __init__(self) -> None:
            super().__init__()
            # NOTE[GX] if target_frame is a string it works thanks to selement string magic!
            self._target_frame = target_frame

        def _first_macro(self) -> bool:
            # NOTE[CC]: None is the default of the kind of target, resolved at use (20-dec-2026)
            if first_macro is None:
                return _macro_target(self._target_frame) is None
            return first_macro

        def _scope_instance(self) -> SElement | None:
            if scope is None:
                return None
            reference = self._node_reference
            assert reference is not None, f"{PARANOIA_VALUE_ERROR}: Node is unfastened"
            path = reference.graph.nodes[reference.node]['_path']
            ancestors = path[-2:0:-1]  # nearest first, without the macro and node zero
            if isinstance(scope, int):
                return ancestors[min(scope, len(ancestors) - 1)] if ancestors else None
            # `==`: a class equals its id, so a name works as the class
            enclosing = next((a for a in ancestors if type(a) == scope), None)
            if enclosing is None:
                raise ByronOperatorFailure(f"no frame {scope!r} encloses the global reference: ...")
            return enclosing

        def get_potential_targets(self, tree) -> list[int | None]:
            G = self._node_reference.graph
            provide_tags(G, '_path', '_typepath', force=True)
            # NOTE[CC]: every macro is a valid target, those cast from strings too (20-dec-2026)
            nodes = select_nodes(G, element=Macro, within=target_frame, order='id')
            enclosing = self._scope_instance() if scope is not None else None
            if enclosing is not None:
                inside = set(select_nodes(G, within=enclosing))
                nodes = (n for n in nodes if n in inside)
            targets = [(n, G.nodes[n]['_typepath']) for n in nodes]
            if self._first_macro():
                # NOTE[CC]: fix, the first macro is the first in preorder, not the smallest id (21-dec-2026)
                rank = {n: i for i, n in enumerate(select_nodes(G, element=Macro, within=target_frame))}
                first = dict()  # the first macro of each instance
                for n, p in targets:
                    instance = G.nodes[n]['_path'][p.index(target_frame)]
                    if instance not in first or rank[n] < rank[first[instance]]:
                        first[instance] = n
                kept = set(first.values())
                targets = [(n, p) for n, p in targets if n in kept]
            return [t[0] for t in targets]

        def mutate(self, strength: float = 1.0) -> None:
            # [step 1]
            assert self.is_fastened, f"{PARANOIA_VALUE_ERROR}: Node is unfastened"
            G = self._node_reference.graph
            tree = get_syntactic_tree(G)
            provide_tags(G, '_typepath')
            macro = _macro_target(self._target_frame)  # a name is resolved only now
            assert macro is None or not first_macro, ...
            # [step 2]
            potential_targets = self.get_potential_targets(tree)
            enclosing = self._scope_instance() if scope is not None else None
            # NOTE[CC]: fix, the existing targets are taken before a forced creation turns the list into [None] (20-dec-2026)
            existing_targets = set(potential_targets)
            # [step 3]
            # force mutation to be a mutation
            if self.value in potential_targets:
                potential_targets.remove(self.value)
                if not potential_targets and not creative_zeal:
                    raise ByronOperatorFailure("No other target for a global reference with no creative zeal")
            # [step 4]
            if not potential_targets and creative_zeal > 0:
                potential_targets = [None]
            elif isinstance(creative_zeal, int):
                potential_targets += [None] * creative_zeal  # N 'creation slots'
            elif rrandom.boolean(p_true=creative_zeal):
                potential_targets = [None]  # force creation with p = creative_zeal
            # [step 5]
            # don't use strength (not meaningful)
            target = rrandom.choice(potential_targets) if potential_targets else None
            if target is None and macro is not None:
                # [step 6]
                # NOTE[CC]: a new macro is created only in a bunch that can hold
                # it (19-dec-2026)
                hosts = _host_nodes(G, macro, enclosing)
                if hosts:
                    target = _add_to_bunch(G, rrandom.choice(hosts), macro).node
            elif target is None:
                # [step 7]
                # NOTE[CC]: fix, growing a bunch ignored first_macro
                # (13-dec-2026)
                growable_nodes = list()
                if not self._first_macro():
                    growable_nodes = list(
                        select_nodes(G, element=MacroBunch, growable=True, within=self._target_frame, order='genome')
                    )
                if growable_nodes and enclosing is not None:
                    inside = set(select_nodes(G, within=enclosing))
                    growable_nodes = [n for n in growable_nodes if n in inside]
                if growable_nodes:
                    node = rrandom.choice(growable_nodes)
                    new_macro_type = rrandom.choice(G.nodes[node]['_selement'].POOL)
                    target = _add_to_bunch(G, node, new_macro_type).node
                elif enclosing is not None:
                    pass  # a new tree hangs from node zero, outside any scope
                else:
                    new_node = unroll_selement(self._target_frame, self._node_reference.graph)
                    self._node_reference.graph.add_edge(NODE_ZERO, new_node.node, _type=SYNTAX)
                    initialize_subtree(new_node)
                    new_tree = get_syntactic_tree(G)
                    new_potential_targets = [
                        t for t in self.get_potential_targets(new_tree) if t not in existing_targets
                    ]
                    if self.value in new_potential_targets:
                        new_potential_targets.remove(self.value)
                    if new_potential_targets:
                        target = rrandom.choice(new_potential_targets)
            # [step 8]
            if target is None:
                raise ByronOperatorFailure
            # [step 9]
            self.value = target
            for ccomp in tuple(nx.weakly_connected_components(self.graph)):
                if NODE_ZERO not in ccomp:
                    # NOTE[CC]: fix, the nodes were removed in set order, and the ownership patch depends on it (18-dec-2026)
                    remove_nodes(self.graph, sorted(ccomp))

    target = f"'{target_frame}'" if isinstance(target_frame, str) else f"{target_frame}"
    if scope is not None:
        target += f" @{scope!r}" if isinstance(scope, str) else f" @{scope}"
    T._patch_info(name=f"GlobalReference[{target}]")
    return T
```
