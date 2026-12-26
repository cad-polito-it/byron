# Data Structures

This page describes how Byron represents candidate solutions: how a grammar becomes a set of classes, and how an individual stores its genome as a typed directed multigraph. It is meant for those who write genetic operators, evaluators or tools that read or change individuals.

## Table of Contents

- [Overview](#overview)
- [From the grammar to classes](#from-the-grammar-to-classes)
- [The genome](#the-genome)
- [Nodes](#nodes)
- [Edges](#edges)
- [Parameters](#parameters)
- [An example](#an-example)
- [From the genome to the phenotype](#from-the-genome-to-the-phenotype)
- [The individual](#the-individual)
- [Validity](#validity)
- [Accessing the genome](#accessing-the-genome)
- [The population](#the-population)
- [Saving and loading](#saving-and-loading)

---

## Overview

Byron works on three levels:

| Level | What it is | Where |
|---|---|---|
| **Grammar** | The rules: constraints and checks, written as classes | `byron.g`, [`src/byron/grammar/`](src/grammar/) |
| **Genotype** | A syntactic tree, with the references between its nodes: the genome of an [`Individual`](src/classes/individual/Individual.md), a networkx `MultiDiGraph` | [`src/byron/classes/individual.py`](files.md#byron.classes.individual) |
| **Phenotype** | The text dump of the program, produced by `Individual.create_phenotype()` and cached by `Individual.phenotype` | `src/byron/classes/individual.py` |

The factories of the grammar build *classes*, not objects. Each node of a genome holds an *instance* of one of these classes. Edges of two kinds connect the nodes: `SYNTAX` edges form the **syntactic tree**, rooted in node zero; `LINK` edges are the references between nodes, such as the target of a jump.

## From the grammar to classes

The factories in `byron.g` (`macro`, `sequence`, `alternative`, `bunch`, `bnf`, [`integer_parameter`](src/grammar/parameter/integer_parameter.md), [`float_parameter`](src/grammar/parameter/float_parameter.md), [`ieee_float_parameter`](src/grammar/parameter/ieee_float_parameter.md), [`choice_parameter`](src/grammar/parameter/choice_parameter.md), [`array_parameter`](src/grammar/parameter/array_parameter.md), [`float_array_parameter`](src/grammar/parameter/float_array_parameter.md), [`local_reference`](src/grammar/parameter_structural_local/local_reference.md), [`global_reference`](src/grammar/parameter_structural_global/global_reference.md), [`frame_parameter`](src/grammar/parameter_structural_global/frame_parameter.md), [`make_shared_parameter`](src/grammar/shared/make_shared_parameter.md), ...) return new subclasses of three base classes, all derived from [`SElement`](src/classes/selement/SElement.md) (syntactic element):

- **[`Macro`](src/classes/macro/Macro.md)**: a fragment of text with named placeholders, such as `'add r{r}'`. `PARAMETERS` maps each placeholder to a parameter class. A [`MacroAlternative`](src/classes/macro/MacroAlternative.md) is a macro that takes one of the forms in its `ALTERNATIVES`, which are macros: the instance in the node holds the current form, and takes from it the text and the parameters.
- **[`FrameABC`](src/classes/frame/FrameABC.md)**: a container. `successors` lists the element types to unroll below it. The kinds are marked by mixin classes:
  - [`FrameSequence`](src/classes/frame/FrameSequence.md): a fixed list of elements, in order (`SEQUENCE`);
  - [`FrameAlternative`](src/classes/frame/FrameAlternative.md): one element chosen among `ALTERNATIVES`, at least one of which is a frame;
  - [`MacroBunch`](src/classes/frame/MacroBunch.md): a variable number of macros drawn from `POOL`, between `SIZE[0]` and `SIZE[1] − 1` (`SIZE` is a half-open range);
  - [`FrameBunch`](src/classes/frame/FrameBunch.md): the same, with frames instead of macros.
- **[`ParameterABC`](src/classes/parameter/ParameterABC.md)**: a value that a macro needs, such as an integer, a choice, an array of symbols, or a reference to another node.

The metaclass [`SElementMeta`](src/classes/selement/SElementMeta.md) gives each generated class a unique `BYRON_CLASS_ID` and makes classes comparable to that string. The grammar as a whole is identified by its **top frame**, the class passed to the EA.

## The genome

The genome of an individual is a `networkx.MultiDiGraph`. Graph-level attributes:

| Attribute | Content |
|---|---|
| `top_frame` | The top frame class of the grammar. |
| `_signature` | The digest of the signature of the grammar (`byron.g.signature`), to detect individuals of a different grammar; also `individual.signature`. |
| `_providers` | The set of tag providers already run on the graph (see `_path` below). |
| `_shared` | The values of the shared parameters of the genome, one per shared class ([`make_shared_parameter`](src/grammar/shared/make_shared_parameter.md)), created when the first instance is bound; copied with the genome by `clone`. |

A new individual contains only node zero (`NODE_ZERO`); unrolling the top frame adds a subtree below it.

## Nodes

Node identifiers are instances of [`Node`](src/classes/node/Node.md), a subclass of `int` drawn from the counter `'node'` of `IDS` ([`src/byron/classes/ids.py`](files.md#byron.classes.ids), the only source of ids in Byron), so that the ids are unique across all individuals of a process. They print as `n1`, `n2`, ... `NODE_ZERO` is `Node(0)`.

Each node is a dictionary of attributes:

| Attribute | Content |
|---|---|
| `_type` | `MACRO` (`'macro'`) or `FRAME` (`'frame'`). |
| `_selement` | The instance of the macro or frame class. |
| *placeholder name* | For a macro, one parameter instance per placeholder, stored under its name (e.g., `r`, `t`). |
| `_path`, `_typepath` | Optional tags: `_typepath` is the TypePath of the node, the classes of the elements from node zero down to the node, and `_path` the element instances along its path (see **Path** and **TypePath** in `docs/terminology.md`). They are computed on demand by [`provide_tags`](src/tools/providers/provide_tags.md) ([`src/byron/tools/providers.py`](files.md#byron.tools.providers)), which global references use for their scope and `first_macro`. To select nodes by path, use [`select_nodes`](src/tools/selector/select_nodes.md) (see below), which computes the paths itself. |
| `%old_label` | Set by `clone`: the id of the node in the original individual. |

**Node zero** holds a [`MacroZero`](src/classes/readymade_macros/MacroZero.md), a macro whose text is the header of the phenotype ("Automagically written by Byron ..."). It is the root of the syntactic tree; the subtree of the top frame is attached to it, and so are the extra subtrees created by global references and frame parameters.

Frames are kept as nodes even though they produce no text by themselves: they record the structure, so that operators can find, for example, every bunch of a given type, and they carry the extra parameters that shape the text of their descendants.

## Edges

Every edge has a `_type` attribute.

| `_type` | From → to | Key | Meaning |
|---|---|---|---|
| `SYNTAX` (`'syntax'`) | parent → child | `0` | The syntactic tree: a frame contains its children. |
| `LINK` (`'link'`) | macro → target | the key of the parameter | A structural parameter of the macro points to the target. |

**`SYNTAX` edges** form a tree rooted in node zero. Taken alone, they must form an arborescence ([`Individual.syntactic_tree`](src/classes/individual/Individual.md) asserts it). The order of the children is the order of the out-edges, which is the order in which they appear in the phenotype; [`set_successors_order`](src/tools/graph/set_successors_order.md) changes it by removing and re-adding the edges. [`get_syntactic_tree`](src/tools/graph/get_syntactic_tree.md) returns the tree as a cached `DiGraph` with only these edges.

The key of a `SYNTAX` edge is always `0`: networkx cannot store `None` as a key (it means "choose one", and picks the first free integer), and no node has two `SYNTAX` edges to the same child. The keys of the `LINK` edges are parameter ids, which start at 1, so the two kinds never collide; the paranoia checks verify both.

**`LINK` edges** are the reason why the genome is a multigraph rather than a tree: a node can be the target of several references, a macro can have several references, and a reference can point back to its own macro. The key of the edge is the key of the parameter that owns it, which tells apart parallel edges between the same pair of nodes. A `LINK` edge always starts at a macro, a leaf of the syntactic tree; it ends at a macro for the local and global references, and at the root of a packed tree, a frame, for a frame parameter.

Since every node has exactly one incoming `SYNTAX` edge (except node zero), a node with an in-degree above 1 is the target of at least one reference. This is how the phenotype decides where to write labels.

## Parameters

Parameters are objects stored as node attributes, under the name of their placeholder. Each has a `key`, a unique integer from the counter `'parameter'` of `IDS`, and a `value`; `mutate(strength)` changes the value, from a completely new random value (`strength == 1`) to a small perturbation (`strength` close to 0).

| Base class | Examples | Value |
|---|---|---|
| [`ParameterIntegerABC`](src/classes/parameter/ParameterIntegerABC.md) | [`integer_parameter`](src/grammar/parameter/integer_parameter.md) | An integer in a half-open range; it mutates by a creep of ±1 steps. |
| [`ParameterFloatABC`](src/classes/parameter/ParameterFloatABC.md) | [`float_parameter`](src/grammar/parameter/float_parameter.md), [`ieee_float_parameter`](src/grammar/parameter/ieee_float_parameter.md) | A float in a range; it mutates as in an evolution strategy, with its own self-adapting standard deviation. |
| [`ParameterArrayABC`](src/classes/parameter/ParameterArrayABC.md) | [`array_parameter`](src/grammar/parameter/array_parameter.md) | A sequence of symbols. |
| [`ParameterFloatArrayABC`](src/classes/parameter/ParameterFloatArrayABC.md) | [`float_array_parameter`](src/grammar/parameter/float_array_parameter.md) | A fixed-length array of floats, written as a string; its elements mutate as floats, with one standard deviation for all. |
| [`ParameterChoiceABC`](src/classes/parameter/ParameterChoiceABC.md) | [`choice_parameter`](src/grammar/parameter/choice_parameter.md) | One of the alternatives. |
| [`ParameterAlternative`](src/classes/parameter/ParameterAlternative.md) | [`alternative`](src/grammar/frame/alternative.md), `P1 \| P2` | The value of its current form, one of several parameters, local and global references included; frame parameters and shared parameters cannot be a form. |
| [`ParameterSharedABC`](src/classes/parameter/ParameterSharedABC.md) | [`make_shared_parameter`](src/grammar/shared/make_shared_parameter.md) | A value shared with the other instances of its class in the genome, kept in the graph attribute `_shared`. |
| [`ParameterLocalReferenceABC`](src/classes/parameter/ParameterLocalReferenceABC.md) | [`local_reference`](src/grammar/parameter_structural_local/local_reference.md) | A node of the genome, a sibling of the macro. |
| [`ParameterGlobalReferenceABC`](src/classes/parameter/ParameterGlobalReferenceABC.md) | [`global_reference`](src/grammar/parameter_structural_global/global_reference.md) | A node of the genome, anywhere. |
| [`ParameterFrameABC`](src/classes/parameter/ParameterFrameABC.md) | [`frame_parameter`](src/grammar/parameter_structural_global/frame_parameter.md) | A node of the genome, the root of a tree written as the value. |

The classes are in [`src/byron/classes/parameter.py`](files.md#byron.classes.parameter), and the last three derive from [`ParameterStructuralABC`](src/classes/parameter/ParameterStructuralABC.md). [`counter_parameter`](src/grammar/parameter/counter_parameter.md), numbered at each dump (or, with `numbered_at_dump=False`, taking a new number at each mutation), derives from [`ParameterABC`](src/classes/parameter/ParameterABC.md) directly. Each of these ABCs gets its own parameter mutation, `parameter_mutation_<kind>`, and the alternatives [`parameter_alternative_mutation`](src/operators/mutations/parameter_alternative_mutation.md), plus [`parameter_mutation_any`](src/operators/mutations/parameter_mutation_any.md) for all the parameters (see [the operators](operators.md#parameter-mutations)). Until 22-Dec-2026 choice parameters derived from `ParameterABC`, and both kinds of references from `ParameterStructuralABC`.

**Structural parameters** do not store their value: they read it from the graph. [References and links](references.md) explains them in depth, with what the phenotype writes for each, why, and in what order. A structural parameter is *fastened* to its node (`fasten(NodeReference(G, node))`); its value is the target of the `LINK` edge that leaves that node with the parameter's key, and setting the value replaces that edge. When a subtree is copied or relabeled, its structural parameters must be fastened again ([`fasten_subtree_parameters`](src/tools/graph/fasten_subtree_parameters.md)), which also gives them new keys. An alternative of parameters is fastened too, since its form may be a reference: the property `reference` of any parameter gives the structural parameter that holds the target, be it the parameter itself or the current form of an alternative, or `None`.

- A **local reference** points to a sibling of its own macro, that is, another child of the same frame. Its flags restrict the targets to the preceding siblings (`backward`), the macro itself (`loop`) and the following siblings (`forward`); `potential_targets` lists the allowed ones.
- A **global reference** points to a macro, by default the first one (`first_macro`), of a frame of a given type anywhere in the individual. When no suitable target exists, it can create one: it adds a macro to a growable bunch of that type, or unrolls a new subtree of that frame and attaches it to node zero. Such a subtree is printed where `FORCED_PARENT` says, if the frame has one. The target may also be a macro class, an alternative of macros included; a reference to a macro also finds the alternatives that are now in the form of that macro. A new macro is then added to a bunch of the individual whose pool contains it, and the reference fails if there is none with room.
- A **frame parameter** (`ParameterFrameABC`) points to the root of a *packed tree*, an instance of a frame hung from node zero, and its value in the phenotype is the text of that tree, as a single string; the tree is not printed on its own. With `strip=True` (the default) the texts of its macros are joined with one space, so a condition or an expression fits in one line; with `strip=''` they are joined with nothing; with `strip=None` it keeps its own lines, e.g., a block of statements; `strip` may also be a function from `str` to `str`, applied to the dump, or `'sympy'`, to simplify an expression with SymPy. The operators change the nodes of the tree as any other node, while a mutation of the parameter, with strength 1, replaces the whole tree with a new random one; with a smaller strength, it changes a copy of the tree in a few random steps, each one mutating a parameter of a macro or giving another form to an alternative, e.g., a production of a `bnf`, generated from scratch. Several frame parameters may share a tree: `creative_zeal` says how eagerly a parameter gets its own, and the default, `1.0`, always gives it one. The frame may be given by name, so it may contain frame parameters of itself; the text of a packed tree never includes itself.

```python
cond = byron.g.bnf([[var], [var, op, byron.g.SELF]])
block = byron.g.bunch([assignment], size=(1, 5))
statement = byron.g.macro(
    'if {c} then\n{b}end',
    c=byron.g.frame_parameter(cond),
    b=byron.g.frame_parameter(block, strip=False),
)
```

## An example

The grammar below describes a program that starts with `start`, ends with `end`, and contains a bunch of three instructions, each an `add` or a backward-only jump:

```python
add = byron.g.macro('add r{r}', r=byron.g.integer_parameter(0, 8))
jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=False))
body = byron.g.bunch([add, jmp], size=(3, 4))
prog = byron.g.sequence([byron.g.macro('start'), body, byron.g.macro('end')])
```

A random individual of this grammar has the following genome:

| Node | `_type` | `_selement` | Parameters |
|---|---|---|---|
| `n0` | macro | [`MacroZero`](src/classes/readymade_macros/MacroZero.md) | |
| `n1` | frame | the `prog` sequence | |
| `n2` | macro | `start` | |
| `n3` | frame | the `body` bunch | |
| `n4` | macro | `add` | `r` = 1 |
| `n5` | macro | `jmp` | `t` = `n4` |
| `n6` | macro | `add` | `r` = 5 |
| `n7` | macro | `end` | |

| Edge | `_type` | Key |
|---|---|---|
| `n0 → n1` | syntax | 0 |
| `n1 → n2`, `n1 → n3`, `n1 → n7` | syntax | 0 |
| `n3 → n4`, `n3 → n5`, `n3 → n6` | syntax | 0 |
| `n5 → n4` | link | 4 (the key of `t`) |

```text
n0  MacroZero
└── n1  prog (sequence)
    ├── n2  start
    ├── n3  body (bunch)
    │   ├── n4  add r1     ◄──┐
    │   ├── n5  jmp ──────────┘  LINK edge of parameter t
    │   └── n6  add r5
    └── n7  end
```

Its phenotype is:

```text
; Automagically written by Byron v0.8a1 on 13-Dec-2026 at 12:39:59
start
n4:
add r1
jmp n4
add r5
end
```

`n4` gets a label because it is the target of a reference (in-degree 2), and the jump prints its target as the node id.

## From the genome to the phenotype

[`Individual.create_phenotype()`](src/classes/individual/Individual.md) visits the syntactic tree depth-first from node zero, following the order of the `SYNTAX` edges, and concatenates the text of each node:

1. `_text_before_node`, then the label `_label` if the node is the target of a reference;
2. for a macro, `_text_before_macro`, the macro text with its placeholders replaced by the parameter values, and `_text_after_macro` (a newline by default);
3. for a frame, `_text_before_frame` and `_text_after_frame`;
4. `_text_after_node`.

The label and the `_text_*` values are format strings, filled like the text of a macro, so they may contain `{_node}`, and literal braces are doubled ({% raw %}`{{`{% endraw %}).

These **extra parameters** start from `DEFAULT_EXTRA_PARAMETERS` and `DEFAULT_OPTIONS` ([`src/byron/global_symbols.py`](files.md#byron.global_symbols)), are overridden by the `EXTRA_PARAMETERS` of every frame along the path, and can be set globally with [`byron.g.set_global_parameter`](src/grammar/defaults/set_global_parameter.md)/[`set_global_option`](src/grammar/defaults/set_global_option.md). They also include `_comment` (`;` by default), used by the header. Bunches with a `SEPARATOR` insert it between their children. A macro can read the whole bag of values, including the node itself as `_node`, a [`NodeView`](src/classes/node_view/NodeView.md).

The packed trees of frame parameters are skipped by the visit. Where a macro has the placeholder of a frame parameter, the tree is dumped in the same way, starting from the extra parameters of the frames around the macro (with `$stripped` and the separator of the tokens forced over them if the parameter is stripped), and the text replaces the parameter in the bag. The root of a packed tree gets no label.

## The individual

[`Individual`](src/classes/individual/Individual.md) wraps the genome with the data the EA needs:

| Property | Content |
|---|---|
| `id` | A unique integer from the counter `'individual'` of `IDS`. |
| `genome` (or `G`) | The `MultiDiGraph`. |
| `top_frame` | The top frame class, from the graph attributes. |
| `fitness` | A [`FitnessABC`](src/classes/fitness/FitnessABC.md), set once by the evaluator; `has_fitness` tells whether it is set. |
| `finalized` | Whether the genotype is final: true from the moment the genetic operator returns the individual. Its genome must not change any more, which the paranoia checks verify; only then can the fitness be set. |
| `phenotype` | The text of the program, cached once the individual is finalized. |
| `lineage` | A [`Lineage(operator, parents)`](src/classes/individual/Lineage.md): the operator that created the individual, and its parents as `weakref.proxy` objects, which may die before the offspring is evaluated. |
| `age` | An [`Age(birth, apparent_age)`](src/classes/individual/Age.md). |
| `valid` | Whether all the node checks pass (see below). |
| `nodes`, `macros`, `frames`, `parameters` | Views of the genome. |
| `syntactic_tree` | The `SYNTAX` tree, as a `DiGraph`. |

`clone` deep-copies the individual, gives it a new id, a new `Age` and a lineage with the original as parent, then **relabels every node** except node zero with new ids. The old id of each node is saved in `%old_label`, and the structural parameters are fastened to the new graph. Genetic operators always work on clones, so the parents are never modified.

## Validity

A genome is *valid* when every node passes the checks of its selement class (`NODE_CHECKS`, added with [`SElement.add_node_check`](src/classes/selement/SElement.md)). The grammar adds checks for the parameter values (`is_correct`), for the size of bunches (the number of children within `SIZE`) and for `max_instances`. The `@genetic_operator` wrapper drops any offspring that is not valid, and [`random_individual`](src/operators/initializers/random_individual.md) retries until it creates a valid one.

The checks do not cover everything the grammar says. In particular, they do not check the order of the children of a [`FrameSequence`](src/classes/frame/FrameSequence.md), nor that a local reference still points in an allowed direction; operators that move nodes, such as [`shuffle_macrobunch`](src/operators/mutations/shuffle_macrobunch.md) and [`shuffle_frame`](src/operators/mutations/shuffle_frame.md), check these themselves and abort when they are broken (`shuffle_frame` only swaps children of the same class in a sequence, so it never breaks its order).

In paranoia mode (when Python runs without `-O`), [`Individual.run_paranoia_checks()`](src/classes/individual/Individual.md) and many `assert` statements also check the consistency of the structure.

## Accessing the genome

| Helper | Module | Use |
|---|---|---|
| [`NodeReference(graph, node)`](src/classes/node_reference/NodeReference.md) | `byron.classes` | A named tuple that identifies a node in a graph; structural parameters are fastened to one. |
| [`NodeView`](src/classes/node_view/NodeView.md) | `byron.classes` | A read-only view of a node: `selement`, `type_`, `parent`, `children`, `path` (the nodes along its path, from node zero), `typepath` (the classes of their elements), `p` (its parameter values), `out_degree`. Macros and node checks receive one, and [`Individual.select`](src/classes/individual/Individual.md) yields them. |
| [`select_nodes(G, ...)`](src/tools/selector/select_nodes.md), `individual.select(...)` | `byron.tools.selector`, `Individual` | The generic selector: the nodes (for `select`, their `NodeView`s) that pass all the given filters: `kind` (`MACRO` or `FRAME`), `element` (a class, e.g. [`MacroBunch`](src/classes/frame/MacroBunch.md), or a name), `typepath` (a partial TypePath), `within` (a node, an element instance or a class on the path), `parameter` (a parameter type the node holds), `min_children`/`max_children`, `growable`/`shrinkable` (bunches), `referenced` (target of a `LINK` edge), `depth`, and any predicate `where` on a `NodeView`. The order is `'preorder'` (the default), `'genome'` or `'id'`; node zero is skipped unless `include_zero`. E.g. `select_nodes(G, element=MacroBunch, growable=True)`. |
| [`get_successors(ref)`](src/tools/graph/get_successors.md) | `byron.tools.graph` | The children along `SYNTAX` edges, in order. |
| [`get_siblings(ref)`](src/tools/graph/get_siblings.md), [`get_predecessor(ref)`](src/tools/graph/get_predecessor.md) | `byron.tools.graph` | The children of the parent (the node included), and the parent. |
| [`get_context(ref)`](src/tools/graph/get_context.md) | `byron.tools.graph` | A [`NodeContext`](src/tools/graph/NodeContext.md) with the node's ancestors (`parents`), `descendants` and `siblings` (the node excluded) in the syntactic tree, and, along `LINK` edges, the nodes that reference it (`referenced`) and those it references (`references`). |
| [`set_successors_order(ref, order)`](src/tools/graph/set_successors_order.md) | `byron.tools.graph` | Reorders the children. |
| [`reorder(G)`](src/tools/graph/reorder.md) | `byron.tools.graph` | Sorts the children of every node of the syntactic tree by the `_order` of their element, stably, the ones without an _order last. The wrapper of the genetic operators applies it to every offspring. |
| [`get_node_parameters(G, root)`](src/tools/graph/get_node_parameters.md) | `byron.tools.graph` | The `(node, parameter)` pairs of the genome or of a subtree. |
| [`get_syntactic_tree(G)`](src/tools/graph/get_syntactic_tree.md) | `byron.tools.graph` | The syntactic tree, cached. |
| [`fasten_subtree_parameters(ref)`](src/tools/graph/fasten_subtree_parameters.md) | `byron.tools.graph` | Fastens again the structural parameters of a subtree. |
| [`discard_useless_components(G)`](src/tools/graph/discard_useless_components.md) | `byron.tools.graph` | Removes the nodes not reachable from node zero. |
| [`unroll_selement(type, G)`](src/operators/graph_tools/unroll_selement.md), [`initialize_subtree(ref)`](src/operators/graph_tools/initialize_subtree.md) | `byron.operators.graph_tools` | Adds the subtree of a frame or macro type, and gives its parameters random values. |

## The population

A [`Population`](src/classes/population/Population.md) ([`src/byron/classes/population.py`](files.md#byron.classes.population)) holds the list of individuals of the current generation (`individuals`), the `top_frame`, the generation counter, the extra parameters used to dump the individuals, and, optionally (`memory=True`), the set of all the individuals ever added. Individuals are added with `+=` and removed by the EA after selection; `life_cycle()` ages them and removes those beyond their lifespan.

## Saving and loading

Individuals, parameters and populations are [`Jsonable`](src/classes/jsonable/Jsonable.md) (`byron.classes.jsonable`): `to_json` returns their state as JSON-able data, and `from_json` restores it into a new object. A genome is serialized as the list of its nodes, in order, each with the number of its element in the description of the grammar (`byron.g.signature`), the ids of its children, and the serialized values of its parameters; a reference saves the id of its target. Classes are never saved: when loading, the numbers are matched to the elements of the current grammar. See [checkpointing](checkpointing.md).
