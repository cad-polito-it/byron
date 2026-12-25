# Crossovers by Example

A crossover mixes two or more parents. All the built-in crossovers of Byron take two parents and return two offspring; an offspring equal to a parent is dropped. The [Genetic Operators](../operators.md) page is the reference; see also the pages of [initializers](initializers), which explains the three views of an individual and the grammar, and of [mutations](mutations).

All the examples cross the same two programs, `a` and `b`, both generated on the page of [initializers](initializers).

## Variants: `_exact`, `_approx_1`, `_approx_2`, `_any`

A crossover takes something from one parent and puts it into the other, so it first has to decide which parts of the two parents may be exchanged: two macro bunches for the `macro_bunch` crossovers, two nodes for `swap_frame`. Each node has a **type path**, i.e., the classes of the nodes met going down the syntactic tree from node zero to the node itself. Two nodes are compatible when the *ends* of their type paths are equal, and the suffix of the operator says how long that end is.

| Suffix | What must be equal | In short |
|---|---|---|
| `_exact` | the whole type path | same place in the syntactic tree |
| `_approx_2` | the last three classes | same class, parent, and grandparent |
| `_approx_1` | the last two classes | same class and parent |
| `_any` | the last class | same class, anywhere |

For example, suppose that the same bunch `B` can appear inside a loop, both in the main program and in a function:

```text
parent 1:  top › main     › loop › B
parent 2:  top › function › loop › B
```

The two instances of `B` are compatible for `_any` (both are a `B`) and for `_approx_1` (both are a `B` inside a `loop`), but not for `_approx_2` (`main` is not `function`), nor for `_exact`.

Two nodes of different classes are never exchanged, whatever the variant. A looser variant finds more compatible pairs: it aborts less often, and it can move code to a place where it was not generated. In the toy programs of this page, for instance, only `swap_frame_any` can exchange a `mov` of the body with a `mov` of a procedure, because the two are in different bunches.

The suffix changes only which pairs may be chosen, not what the crossover does with them: each variant is a [specialization](mutations#specializing-functions) of the same function, and a separate operator, with its own statistics. All the examples use `_exact`.

## macro_bunch_swap

Swaps the macros in a random position that both bunches have, then, according to `strength`, in further positions. The sizes of the bunches do not change.

Here, with `strength=0.3`, the third and the fifth instructions of the bodies are swapped. The example uses `macro_bunch_swap_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
mov bx, 46
mov ax, 92
mov cx, 28
add dx, dx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
mov bx, 46
jnz n5
mov cx, 28
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
add bx, bx
mov ax, 92
dec cx
add dx, dx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

**Forest**

*Parent 1*

<img src="figures/a-forest.svg" alt="Forest of a">

*Parent 2*

<img src="figures/b-forest.svg" alt="Forest of b">

*Offspring 1*

<img src="figures/macro-bunch-swap-exact-1-forest.svg" alt="Forest of macro-bunch-swap-exact-1">

*Offspring 2*

<img src="figures/macro-bunch-swap-exact-2-forest.svg" alt="Forest of macro-bunch-swap-exact-2">

**LGP**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/b-lgp.svg" alt="LGP of b"></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><img src="figures/macro-bunch-swap-exact-1-lgp.svg" alt="LGP of macro-bunch-swap-exact-1"></td><td valign="top"><img src="figures/macro-bunch-swap-exact-2-lgp.svg" alt="LGP of macro-bunch-swap-exact-2"></td></tr>
</table>

## macro_bunch_one_cut_equal

For two bunches of the same size, draws one cut, the same for both, and exchanges the tails.

Here the bunches are cut after the fourth instruction: the two last ones change parent. The example uses `macro_bunch_one_cut_equal_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
mov bx, 46
mov ax, 92
mov cx, 28
add dx, dx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
mov cx, 28
add dx, dx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
mov bx, 46
mov ax, 92
dec cx
inc cx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

**Forest**

*Parent 1*

<img src="figures/a-forest.svg" alt="Forest of a">

*Parent 2*

<img src="figures/b-forest.svg" alt="Forest of b">

*Offspring 1*

<img src="figures/macro-bunch-one-cut-equal-exact-1-forest.svg" alt="Forest of macro-bunch-one-cut-equal-exact-1">

*Offspring 2*

<img src="figures/macro-bunch-one-cut-equal-exact-2-forest.svg" alt="Forest of macro-bunch-one-cut-equal-exact-2">

**LGP**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/b-lgp.svg" alt="LGP of b"></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><img src="figures/macro-bunch-one-cut-equal-exact-1-lgp.svg" alt="LGP of macro-bunch-one-cut-equal-exact-1"></td><td valign="top"><img src="figures/macro-bunch-one-cut-equal-exact-2-lgp.svg" alt="LGP of macro-bunch-one-cut-equal-exact-2"></td></tr>
</table>

## macro_bunch_one_cut_different

Draws a cut in each bunch, independently, and exchanges the tails. The bunches may change size, within their limits.

Here the first offspring takes the first three instructions of parent 1 and the last two of parent 2, five in all; the second one gets the other seven. Its `jnz`, whose target stayed behind, gets a new one. The example uses `macro_bunch_one_cut_different_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
mov bx, 46
mov ax, 92
mov cx, 28
add dx, dx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>call n11
mov cx, 76
add bx, bx
mov cx, 28
add dx, dx
halt
n11:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n13
mov bx, 46
n6:
mov ax, 92
jnz n6
dec cx
inc cx
halt
n13:
dec ax
inc bx
ret</pre></td></tr>
</table>

**Forest**

*Parent 1*

<img src="figures/a-forest.svg" alt="Forest of a">

*Parent 2*

<img src="figures/b-forest.svg" alt="Forest of b">

*Offspring 1*

<img src="figures/macro-bunch-one-cut-different-exact-1-forest.svg" alt="Forest of macro-bunch-one-cut-different-exact-1">

*Offspring 2*

<img src="figures/macro-bunch-one-cut-different-exact-2-forest.svg" alt="Forest of macro-bunch-one-cut-different-exact-2">

**LGP**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/b-lgp.svg" alt="LGP of b"></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><img src="figures/macro-bunch-one-cut-different-exact-1-lgp.svg" alt="LGP of macro-bunch-one-cut-different-exact-1"></td><td valign="top"><img src="figures/macro-bunch-one-cut-different-exact-2-lgp.svg" alt="LGP of macro-bunch-one-cut-different-exact-2"></td></tr>
</table>

## macro_bunch_two_cut

Draws two cuts in each bunch and exchanges the segments between them, which may have different lengths.

Here the three instructions `mov`, `add`, `jnz` of parent 1 are exchanged with the two `mov bx, 46`, `mov ax, 92` of parent 2. The `jnz` still jumps to the instruction before it. The example uses `macro_bunch_two_cut_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
mov bx, 46
mov ax, 92
mov cx, 28
add dx, dx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>call n11
mov bx, 46
mov ax, 92
dec cx
inc cx
halt
n11:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n13
mov cx, 76
n6:
add bx, bx
jnz n6
mov cx, 28
add dx, dx
halt
n13:
dec ax
inc bx
ret</pre></td></tr>
</table>

**Forest**

*Parent 1*

<img src="figures/a-forest.svg" alt="Forest of a">

*Parent 2*

<img src="figures/b-forest.svg" alt="Forest of b">

*Offspring 1*

<img src="figures/macro-bunch-two-cut-exact-1-forest.svg" alt="Forest of macro-bunch-two-cut-exact-1">

*Offspring 2*

<img src="figures/macro-bunch-two-cut-exact-2-forest.svg" alt="Forest of macro-bunch-two-cut-exact-2">

**LGP**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/b-lgp.svg" alt="LGP of b"></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><img src="figures/macro-bunch-two-cut-exact-1-lgp.svg" alt="LGP of macro-bunch-two-cut-exact-1"></td><td valign="top"><img src="figures/macro-bunch-two-cut-exact-2-lgp.svg" alt="LGP of macro-bunch-two-cut-exact-2"></td></tr>
</table>

## macro_bunch_uniform

For two bunches of the same size, each position of the first offspring takes the macro of the second parent with probability `strength / 2`, and the second offspring takes the other one.

Here the third, the fourth and the sixth positions are exchanged. The example uses `macro_bunch_uniform_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
mov bx, 46
mov ax, 92
mov cx, 28
add dx, dx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
mov bx, 46
mov ax, 92
dec cx
add dx, dx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
n5:
add bx, bx
jnz n5
mov cx, 28
inc cx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

**Forest**

*Parent 1*

<img src="figures/a-forest.svg" alt="Forest of a">

*Parent 2*

<img src="figures/b-forest.svg" alt="Forest of b">

*Offspring 1*

<img src="figures/macro-bunch-uniform-exact-1-forest.svg" alt="Forest of macro-bunch-uniform-exact-1">

*Offspring 2*

<img src="figures/macro-bunch-uniform-exact-2-forest.svg" alt="Forest of macro-bunch-uniform-exact-2">

**LGP**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/b-lgp.svg" alt="LGP of b"></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><img src="figures/macro-bunch-uniform-exact-1-lgp.svg" alt="LGP of macro-bunch-uniform-exact-1"></td><td valign="top"><img src="figures/macro-bunch-uniform-exact-2-lgp.svg" alt="LGP of macro-bunch-uniform-exact-2"></td></tr>
</table>

## swap_frame

Exchanges a whole subtree between the two parents. The node may be a frame, a whole bunch, or a single macro with parameters. The references follow: those inside the subtree keep their targets, and those from outside to the old root reach the new one.

Here the two procedures are exchanged: each `call` now runs the procedure of the other parent, and the bodies do not change. The example uses `swap_frame_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td><td valign="top"><pre>inc ax
call n12
mov bx, 46
mov ax, 92
mov cx, 28
add dx, dx
halt
n12:
dec ax
inc bx
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc cx
halt
n12:
dec ax
inc bx
ret</pre></td><td valign="top"><pre>inc ax
call n12
mov bx, 46
mov ax, 92
mov cx, 28
add dx, dx
halt
n12:
inc dx
dec dx
mov cx, 79
ret</pre></td></tr>
</table>

**Forest**

*Parent 1*

<img src="figures/a-forest.svg" alt="Forest of a">

*Parent 2*

<img src="figures/b-forest.svg" alt="Forest of b">

*Offspring 1*

<img src="figures/swap-frame-exact-1-forest.svg" alt="Forest of swap-frame-exact-1">

*Offspring 2*

<img src="figures/swap-frame-exact-2-forest.svg" alt="Forest of swap-frame-exact-2">

**LGP**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/b-lgp.svg" alt="LGP of b"></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><img src="figures/swap-frame-exact-1-lgp.svg" alt="LGP of swap-frame-exact-1"></td><td valign="top"><img src="figures/swap-frame-exact-2-lgp.svg" alt="LGP of swap-frame-exact-2"></td></tr>
</table>
