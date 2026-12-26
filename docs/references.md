# References and Links

This page explains how one part of a Byron program refers to another: the three kinds of reference, the `LINK` edges that store them, and what [`Individual.create_phenotype`](src/classes/individual/Individual.md) writes for them, why, and in what order. It complements [the data structure](data.md), which describes the genome as a whole.

## Table of Contents

- [Three kinds of reference](#three-kinds-of-reference)
- [Scopes](#scopes)
- [LINK edges](#link-edges)
- [What a reference writes](#what-a-reference-writes)
- [Labels](#labels)
- [What is dumped, in what order](#what-is-dumped-in-what-order)
- [Frame parameters](#frame-parameters)
- [An example](#an-example)
- [What is not dumped](#what-is-not-dumped)

## Three kinds of reference

A *reference* is a structural parameter ([`ParameterStructuralABC`](src/classes/parameter/ParameterStructuralABC.md)): a parameter of a macro whose value is another node of the genome. The grammar offers three of them, each with its own ABC: [`ParameterLocalReferenceABC`](src/classes/parameter/ParameterLocalReferenceABC.md), [`ParameterGlobalReferenceABC`](src/classes/parameter/ParameterGlobalReferenceABC.md) and [`ParameterFrameABC`](src/classes/parameter/ParameterFrameABC.md), defined in [`src/byron/classes/parameter.py`](files.md#byron.classes.parameter).

| Kind | Factory | Target | In the macro, `{p}` writes | The target is written |
|---|---|---|---|---|
| Local reference | [`byron.g.local_reference(backward, loop, forward)`](src/grammar/parameter_structural_local/local_reference.md) | A sibling of the macro: another child of the same frame, or the macro itself | the name of the target, e.g. `n36` | in its place, with a label |
| Global reference | [`byron.g.global_reference(frame, first_macro, creative_zeal, scope)`](src/grammar/parameter_structural_global/global_reference.md) | A macro inside an instance of `frame`, anywhere in the individual, or a macro of a class; a new instance may be created for it | the name of the target | in its place, with a label; a new instance of a frame is a separate tree, written after the program; a new macro is added to a bunch that can hold it |
| Frame parameter | [`byron.g.frame_parameter(frame, creative_zeal, strip)`](src/grammar/parameter_structural_global/frame_parameter.md) | The root of a separate instance of `frame`, its *packed tree* | the text of the packed tree | only inside the macros of its frame parameters, never on its own |

Local references are jumps within a block, such as loops and branches. Global references are calls, such as a call to a subroutine. A frame parameter is a piece of program used as a value, such as the condition of an `if` or the body of a loop.

Local and global references may also be forms of an alternative of parameters ([`ParameterAlternative`](src/classes/parameter/ParameterAlternative.md)): with `t=byron.g.local_reference() | byron.g.global_reference(proc) | 'end'`, the macro `'jmp {t}'` jumps to a sibling, to a procedure, or to a fixed label. The macro has a `LINK` edge only while the form is a reference; everything on this page applies to it then. When a reference loses its target, e.g., after a crossover, it gets a new one and the form stays; a mutation that draws a reference without any legal target fails. A frame parameter cannot be such a form.

## Scopes

A global reference sees the whole individual: a variable used in a subroutine may be declared in another function. `scope` restricts it to the subtree of one enclosing frame. The existing targets must lie inside it, new macros are created only in the bunches inside it, and a new instance of a frame, which would hang from node zero, outside any scope, is never created. After a crossover, a reference whose target is no longer in its scope gets a new one. The crossovers between macro bunches ([`src/byron/operators/macro_bunch_xovers.py`](files.md#byron.operators.macro_bunch_xovers)) keep each local reference at the same offset within the bunch, and copy the procedures that the global references of the copied macros call; the swap of subtrees ([`src/byron/operators/frame_xovers.py`](files.md#byron.operators.frame_xovers)) does the same for the local references of the root of the swapped subtree, among its siblings, and points the references to the old subtree, such as calls, to the same positions of the new one; see [the genetic operators](operators.md).

- `scope=k`, an integer: the frames that enclose the macro of the reference are counted from the nearest, which is 0. Every frame counts, bunches and alternatives of frames included, as well as the frames that the notation for frames creates; an alternative of macros is a macro, and does not count. An integer larger than the number of enclosing frames picks the outermost one.
- `scope='name'`: the nearest enclosing frame with that name (`name=` or `baptize`). The name is resolved when the individuals are built, so it may name a frame defined after the reference. If no enclosing frame has the name, the reference fails, and so does the unrolling: [`random_individual`](src/operators/initializers/random_individual.md) gives up with a [`ByronError`](src/user_messages/exception/ByronError.md) that names the scope.
- A frame class works as a name, but a class exists only after the elements it contains, so it can never enclose the reference: use a level or a name.
- `scope=None`, the default: no restriction.

A level is relative, so one macro can be used in several places. In the Go demo (`examples/demos/golang/lgp-go.ipynb`), `imath` sits in a bunch, inside either the main function or a subroutine, and `scope=1` is the function it is in, in both places:

{% raw %}
```python
imath = byron.g.macro('{var} {op}= {num}', var=byron.g.global_reference(variable, scope=1), op=math_op, num=int8)
subroutine = byron.g.sequence(
    [
        byron.g.macro('func {_node}(foo int8) {{', _label=''),
        byron.g.macro('{var} = foo', var=byron.g.global_reference(variable, scope=0)),
        byron.g.bunch([variable], size=(0, 10, 0)),
        byron.g.bunch([imath], size=(1, 10)),
        byron.g.macro('return {var}\n}}', var=byron.g.global_reference(variable, scope=0)),
    ]
)
```
{% endraw %}

A name does not depend on the depth, so it survives a change of the grammar that adds or removes a frame around the macro.

## LINK edges

A reference stores nothing in itself: its value is the target of the `LINK` edge that leaves its macro with the key of the parameter. Setting the value replaces that edge; a parameter without an edge has no target. The genome is a multigraph precisely because of these edges: a macro may hold several references, several references may point to the same node, even from the same macro, and a reference may point back to its own macro. The key of the edge tells the parallel edges apart. The edge starts at a macro, a leaf of the syntactic tree, and ends at a macro (local and global references) or at the root of a packed tree, a frame (frame parameters).

The other edges, `SYNTAX`, form the structure: a forest of trees hung from node zero. The first tree is the *body*, the unrolled top frame. The others are created by global references (new instances of the target frame; a new macro is never a tree of its own, but goes into a bunch that can hold it) and by frame parameters (packed trees). Every node but node zero has exactly one incoming `SYNTAX` edge, so **a node with an in-degree above 1 is the target of at least one reference**. The dump relies on this to decide where to write labels.

`LINK` edges also decide which trees are kept. After every genetic operator, [`Individual.discard_useless_components`](src/classes/individual/Individual.md) starts from the body and follows `SYNTAX` and `LINK` edges forward; reaching any node of a tree keeps the whole tree, and every tree that is not reached is removed. A subroutine that nobody calls any more, or a packed tree that no frame parameter references, disappears before any evaluator sees the individual.

## What a reference writes

A local or a global reference writes the name of its target node. Node ids are instances of [`Node`](src/classes/node/Node.md), a subclass of `int` that prints as `n` and the number: `{t}` writes `n36`. A format specification is applied to the integer: `{t:d}` writes `36`, `{t:04d}` writes `0036`. A frame parameter writes the text of its packed tree instead (see [Frame parameters](#frame-parameters)).

By default, the numbers are not the ids of the genome, which come from a global counter and grow during the run: [`Individual.create_phenotype`](src/classes/individual/Individual.md) writes the `canonic_representation` of the individual, a copy whose nodes are renumbered from `n0` in the depth-first preorder of the syntactic tree. Evaluators, which read [`Population.dump_individual`](src/classes/population/Population.md), get the same text. With `real_nodes=True`, the ids of the genome are written instead, as checkpoints do. The names are then stable from one run to the next, but not consecutive along the text, since every node takes a number, frames and packed trees included.

## Labels

A target must be named where it is written, so that the program can jump to it or call it. Before a node with an in-degree above 1, the dump writes its `_label`, an extra parameter formatted with the values of the node. The default, `'{_node}:\n'`, writes the name of the node followed by a colon and a new line, matching what the references write. A node gets one label, however many references point to it.

A language may need another syntax: set `_label` in the extra parameters of a frame, of a macro, or globally with [`byron.g.set_global_parameter`](src/grammar/defaults/set_global_parameter.md). A macro may also write its own name and turn the label off, which is useful when the name is part of a declaration:

```python
proc = byron.g.sequence([byron.g.macro('proc_{_node}:', _label=''), body, byron.g.macro('ret')])
call = byron.g.macro('call proc_{p}', p=byron.g.global_reference(proc, creative_zeal=1, first_macro=True))
```

The root of a packed tree never gets a label, although its frame parameters point to it: it is written inside their macros, where no label makes sense. A node inside a packed tree gets its label as usual, and the label is written inside the packed text.

## What is dumped, in what order

[`Individual.create_phenotype`](src/classes/individual/Individual.md) writes the forest depth-first, in preorder: a node, then each of its children with their subtrees. **The children of a node are written in the order of their `SYNTAX` edges** in the genome, which operators set with [`set_successors_order`](src/tools/graph/set_successors_order.md) to insert or move a subtree; cloning, the canonic representation and checkpoints keep it. Until 18-Dec-2026 the children were written in the order of their node ids, and the order of the edges was ignored (H5). The trees come in this order:

1. **The header**, the text of node zero ([`MacroZero`](src/classes/readymade_macros/MacroZero.md), "Automagically written by Byron ..."), unless the option `$dump_header` is false or `$stripped` is set, by the caller or by the top frame.
2. **The body**, the tree of the top frame, which is the first child of node zero.
3. **The other trees hung from node zero**, in the order of their edges, which is the order of creation. These are the instances created by global references, such as subroutines, so they are written after the program, as a list of procedures. A frame whose element declares a `FORCED_PARENT` is moved, for the dump only, under the first node whose element is of that class, after its existing children: this is how subroutines end up inside a given section of the program.
4. **The packed trees are never written in this list.** `create_phenotype` cuts them from its copy of the structure, and each one is written inside the macro of every frame parameter that references it, at the place of its placeholder.

For each node, the dump writes, in order: `_text_before_node`; the label, if the node is the target of a reference and not the root of a packed tree; for a macro, `_text_before_macro`, its text with the placeholders replaced by the values, an optional comment with the path of the node (option `$dump_node_info`), and `_text_after_macro` (a new line by default); for a frame, `_text_before_frame` and `_text_after_frame`; then `_text_after_node`. The label and the `_text_*` values are format strings, filled like the text of a macro, so they may contain `{_node}`, and literal braces are doubled ({% raw %}`{{`{% endraw %}). Bunches with a `SEPARATOR` write it between their children. A [`bnf`](src/grammar/bnf/bnf.md) is stripped by default, with the same values of `strip` as a frame parameter (below): its whole tree is written at once, on one line, followed by `_text_after_macro`; the label of a macro in it stays in the line. Each node reads the extra parameters of the elements along its path, the closest winning; see `create_phenotype` and `_dump_frame_list` in [`Individual`](src/classes/individual/Individual.md) for the details.

## Frame parameters

The text of a packed tree is dumped in the same way as the program, with three differences:

- **It starts from the context of the macro**: the extra parameters of the frames around the macro, not those of the macro itself. A packed tree thus uses the `_label` or the `_comment` of the program, and is stripped if an outer frame declares `$stripped`. The extra parameters of the elements of the packed tree still apply over the context.
- **It is stripped by default.** With `strip=True` (or `' '`), the option `$stripped` is forced, i.e., no node information, and the texts of the macros are joined with one space, so the tree becomes a single line, as a condition or an expression should; with `strip=''` they are joined with nothing. With `strip=None` (or `False`), the options stay as they are around the macro, and a block of statements keeps one statement per line. With a callable, the text is the result of the callable on the dump as it is; with `'sympy'`, the text joined with spaces is parsed and written back by SymPy, e.g., `x * x + x * x * ( 3 + 2 )` becomes `6*x**2`.
- **It replaces the parameter.** The text takes the place of the placeholder; a format specification is applied to the text (`{c:>20}` aligns it).

Packed trees may be nested: a frame parameter inside a packed tree writes its own packed tree inside the text, and so on. The text of a packed tree never includes itself: a frame parameter never targets a tree that reaches it, so a frame may contain frame parameters of itself, by name, as a recursive expression does. Several frame parameters may share a packed tree, and then write the same text; `creative_zeal` decides how often this happens, and its default, `1.0`, gives each parameter its own tree.

A mutation of the parameter depends on its strength: 0 leaves the tree as it is, 1 replaces it with a new random one, and in between the number of steps is drawn as `while rand() < strength`, each step changing a copy of the tree: either a macro mutates one of its parameters (e.g., `<num>` or `<op>`), or an alternative, e.g., a production of a `bnf`, takes another option, whose subtree is generated from scratch (`<expr> <op> <expr>` may become `( <expr> )`). The parameters that share the tree get the new one too if the zeal says so, as with a new tree. The old tree is removed with the useless components after the operator, as is the tree of a parameter that no longer references it.

## An example

The grammar below is a small assembly-like language: a program, between `main:` and `halt`, of additions, backward jumps, conditional forward jumps whose condition is a frame parameter, and calls to procedures, which are created on demand by a global reference.

```python
g = byron.g
var = g.macro('{v}', v=g.choice_parameter(['x', 'y']))
cond = g.sequence([var, g.macro(' {o} ', o=g.choice_parameter(['<', '>'])), var])
add = g.macro('add {v}, {n}', v=g.choice_parameter(['x', 'y']), n=g.integer_parameter(1, 4))
jmp = g.macro('jmp {t}', t=g.local_reference(backward=True, loop=False, forward=False))
branch = g.macro(
    'if {c} goto {t}',
    c=g.frame_parameter(cond),
    t=g.local_reference(backward=False, loop=False, forward=True),
)
proc = g.sequence([g.macro('proc_{_node}:', _label=''), g.bunch([add], size=(1, 3)), g.macro('ret')])
call = g.macro('call proc_{p}', p=g.global_reference(proc, creative_zeal=1, first_macro=True))
top = g.sequence([g.macro('main:'), g.bunch([add, jmp, branch, call], size=(5, 8)), g.macro('halt')])
```

A random individual (`byron.rrandom.seed(0)`) is written, with `real_nodes=True`, as:

```text
; Automagically written by Byron v0.8a1.dev68 on 17-Dec-2026 at 10:07:26
main:
add x, 3
call proc_n43
n36:
if y < y goto n39
jmp n36
if y < y goto n40
n39:
add y, 1
n40:
jmp n36
halt
proc_n43:
add x, 1
ret
```

- `n36`, `n39` and `n40` get a label because references point to them: `n36` is the target of the two backward jumps, which share one label; `n39` and `n40` are the targets of the conditional jumps.
- The two conditions `y < y` are packed trees: each one is a separate tree hung from node zero, written only inside its `if`, on one line, and without a label.
- The procedure was created by the global reference of the `call`. It is the second tree under node zero, the first after the body, so it is written after `halt`; the trees of the two conditions, created later, come after it in the forest, but are never written on their own. Its first macro writes its own name, `proc_n43`, and sets `_label=''`, so no `n43:` line appears; the `call` writes the same name.
- Evaluators read the canonic form, where the same program reads `call proc_n13`, `n6:`, `goto n9`, `goto n10`, `jmp n6`.

## What is not dumped

- **Packed trees on their own**, and the labels of their roots: their text appears only in their macros.
- **Trees that nobody reaches**: a subroutine no longer called, or the old tree of a frame parameter after a mutation. They are removed by [`discard_useless_components`](src/tools/graph/discard_useless_components.md) after each genetic operator, before evaluation.
- **The header**, when `$dump_header` is false or the dump is stripped; **node information**, unless `$dump_node_info` is set, and not inside a stripped packed tree, unless one of its elements sets it again.
- **Nodes marked `$omit_from_dump`**, which only [`byron.as_text`](src/show_element/as_text.md) uses, to hide the header.
- **The ids of the nodes that no reference targets**: names appear only in labels and in the text of references, or where a macro writes `{_node}` itself.
