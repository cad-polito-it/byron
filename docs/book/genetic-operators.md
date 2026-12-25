# Genetic Operators by Example

This page shows what each built-in genetic operator of Byron does to an individual. The [Genetic Operators](../operators.md) page is the reference: it lists the abort conditions, the ignored arguments, and links the note of each operator.

Every example shows the parents and the offspring of the operator in three views: the **dump**, i.e., the text that gets evaluated; the **forest**, i.e., the tree of frames (squares) and macros (circles), with the references as colored arrows; and the **LGP**, i.e., the macros in one column for each tree, as in Linear Genetic Programming. The numbers such as `n4` are those of the nodes: they are assigned again in each individual, so the same macro may have a different number in a parent and in its offspring.

All individuals are generated and changed by the operators themselves, choosing the random seed that gives a readable example: see [`figures/make_figures.py`](figures/make_figures.py).

## Crossover variants: `_exact`, `_approx_1`, `_approx_2`, `_any`

A crossover takes something from one parent and puts it into the other, so it first has to decide which parts of the two parents may be exchanged: two macro bunches for the `macro_bunch` crossovers, two nodes for `swap_frame`. Each node has a **type path**, i.e., the classes of the nodes met going down the tree from node zero to the node itself. Two nodes are compatible when the *ends* of their type paths are equal, and the suffix of the operator says how long that end is.

| Suffix | What must be equal | In short |
|---|---|---|
| `_exact` | the whole type path | same place in the grammar |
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

The suffix changes only which pairs may be chosen, not what the crossover does with them. Each variant is a separate operator, with its own statistics. Mutations and initializers have no variants.

## The parents

Most examples start from the same few individuals.

- A toy assembly program: a body of two to seven instructions, closed by `halt`, and the procedures that it calls. It is the parent of most mutations and the first parent of all crossovers.
- A second program of the same kind: the second parent of all crossovers.
- An individual with a float, a float array, an array of bits, and two instances of the same shared parameter.
- An individual with alternatives of macros (`inc` or `dec`), of parameters (a register or a number after `push`), and of frames (a loop or a test).
- An individual with a macro whose body is a frame parameter.

The grammar of the two programs is:

```python
register = byron.f.choice_parameter(['ax', 'bx', 'cx', 'dx'])
mov = byron.f.macro('mov {r}, {n}', r=register, n=byron.f.integer_parameter(0, 100))
inc = byron.f.macro('inc {r}', r=register)
jnz = byron.f.macro('jnz {t}', t=byron.f.local_reference(backward=True, loop=False, forward=False))
procedure = byron.f.sequence([byron.f.bunch([mov, inc], size=(1, 4)), 'ret'])
call = byron.f.macro('call {p}', p=byron.f.global_reference(procedure, creative_zeal=1))
program = byron.f.sequence([byron.f.bunch([mov, inc, jnz, call], size=(2, 7)), 'halt'])
```

## Initializers (0 parents)

An initializer creates individuals from the grammar alone. Byron has one; the helper [`generate_individual`](../src/operators/initializers/generate_individual.md) only calls it until it gets a valid individual.

### random_individual

Creates an empty individual and unrolls the top frame into it: frames expand into their children, a macro bunch draws how many macros it holds and which ones, parameters get random values, and references get their targets, creating them if needed (here, the procedure called by `call`).

It makes a single attempt: if the individual is not valid, the operator aborts, and the caller tries again. All the parents of this page were created by it.

**Dump**

<table>
<tr><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td></tr>
</table>

**Forest**

*Offspring*

<img src="figures/a-forest.svg" alt="Forest of a">

**LGP**

<table>
<tr><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td></tr>
</table>

## Mutation (1 parent)

A mutation clones its parent and changes the clone.

### add_macro_to_bunch

Picks a macro bunch that is not full, creates a macro of one of the types in its pool, with random parameters, and inserts it at a random position. It aborts if no bunch can grow.

Here `mov dx, 15` enters the body. The `jnz` keeps its target.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>mov cx, 28
n4:
inc dx
mov dx, 15
jnz n4
call n11
halt
n11:
mov ax, 32
inc cx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/add-macro-to-bunch-forest.svg" alt="Forest of add-macro-to-bunch">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/add-macro-to-bunch-lgp.svg" alt="LGP of add-macro-to-bunch"></td></tr>
</table>

### remove_macro_from_bunch

Picks a macro bunch above its minimum size and removes one of its macros, among those that no reference targets. With `strength` below 1, only the macros of the least common types are candidates. It aborts if no bunch can shrink, or if it holds no removable macro.

Here `mov cx, 28` leaves the body. `inc dx` could not: it is the target of `jnz`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>n3:
inc dx
jnz n3
call n9
halt
n9:
mov ax, 32
inc cx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/remove-macro-from-bunch-forest.svg" alt="Forest of remove-macro-from-bunch">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/remove-macro-from-bunch-lgp.svg" alt="LGP of remove-macro-from-bunch"></td></tr>
</table>

### shuffle_macrobunch

Picks a macro bunch with at least two macros and swaps two of them; a higher `strength` makes further swaps more likely. Only the order changes: macros, parameters and references stay as they are.

It aborts if a local reference ends up outside its legal targets, e.g., a backward-only jump now pointing forward.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>n3:
inc dx
mov cx, 28
jnz n3
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/shuffle-macrobunch-forest.svg" alt="Forest of shuffle-macrobunch">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/shuffle-macrobunch-lgp.svg" alt="LGP of shuffle-macrobunch"></td></tr>
</table>

### shuffle_frame

The same as `shuffle_macrobunch`, one level up: it swaps children of a frame that may trade places, i.e., any two children of a frame bunch, or two children of the same class of a sequence. The subtrees are moved as a whole.

Here the two `push` of the top sequence trade places.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>push dx
inc dx
push 83
repeat
dec dx
until zero</pre></td><td valign="top"><pre>push 83
inc dx
push dx
repeat
dec dx
until zero</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/c-forest.svg" alt="Forest of c">

*Offspring*

<img src="figures/shuffle-frame-forest.svg" alt="Forest of shuffle-frame">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/c-lgp.svg" alt="LGP of c"></td><td valign="top"><img src="figures/shuffle-frame-lgp.svg" alt="LGP of shuffle-frame"></td></tr>
</table>

### macro_alternative_mutation

Picks an alternative of macros and gives it another of its forms, with new random parameters. The node keeps its place and its number, so the references to it survive, unless they do not accept the new form.

Here the alternative `inc {r}` or `dec {r}` becomes a `dec`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>push dx
inc dx
push 83
repeat
dec dx
until zero</pre></td><td valign="top"><pre>push dx
dec cx
push 83
repeat
dec dx
until zero</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/c-forest.svg" alt="Forest of c">

*Offspring*

<img src="figures/macro-alternative-mutation-forest.svg" alt="Forest of macro-alternative-mutation">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/c-lgp.svg" alt="LGP of c"></td><td valign="top"><img src="figures/macro-alternative-mutation-lgp.svg" alt="LGP of macro-alternative-mutation"></td></tr>
</table>

### frame_alternative_mutation

Picks an alternative of frames, such as a rule of a `bnf`, and replaces its subtree with a new one, of another form. The references into the old subtree get a new target.

Here the loop `repeat` … `until zero` becomes the test `if zero` … `endif`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>push dx
inc dx
push 83
repeat
dec dx
until zero</pre></td><td valign="top"><pre>push dx
inc dx
push 83
if zero
inc cx
endif</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/c-forest.svg" alt="Forest of c">

*Offspring*

<img src="figures/frame-alternative-mutation-forest.svg" alt="Forest of frame-alternative-mutation">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/c-lgp.svg" alt="LGP of c"></td><td valign="top"><img src="figures/frame-alternative-mutation-lgp.svg" alt="LGP of frame-alternative-mutation"></td></tr>
</table>

### parameter_alternative_mutation

Picks an alternative of parameters and turns it into a parameter of another kind, with a random value. The other parameters of the macro do not change.

Here the register after `push` becomes a number.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>push dx
inc dx
push 83
repeat
dec dx
until zero</pre></td><td valign="top"><pre>push 32
inc dx
push 83
repeat
dec dx
until zero</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/c-forest.svg" alt="Forest of c">

*Offspring*

<img src="figures/parameter-alternative-mutation-forest.svg" alt="Forest of parameter-alternative-mutation">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/c-lgp.svg" alt="LGP of c"></td><td valign="top"><img src="figures/parameter-alternative-mutation-lgp.svg" alt="LGP of parameter-alternative-mutation"></td></tr>
</table>

**About the parameter mutations.** Each of the following operators picks one parameter of its kind, uniformly at random, and mutates it. They abort if the individual has no parameter of the kind, or if the value does not change. With the default `strength` of 1, the new value is drawn from scratch; with a lower one, it stays close to the old one, in a way that depends on the kind.

### parameter_mutation_integer

Changes an integer parameter. With `strength` below 1, the value creeps by small steps of ±1.

Here the number of the `mov` in the body goes from 28 to 72.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>mov cx, 72
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/parameter-mutation-integer-forest.svg" alt="Forest of parameter-mutation-integer">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/parameter-mutation-integer-lgp.svg" alt="LGP of parameter-mutation-integer"></td></tr>
</table>

### parameter_mutation_float

Changes a float parameter. With `strength` below 1, it is mutated as in an Evolution Strategy: the parameter carries its own standard deviation, which adapts itself, and the value takes a normal step.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845]
mask = 0b11111100
a += 5
b -= 5</pre></td><td valign="top"><pre>x = 0.76
w = [0.7579544029403025, 0.420571580830845]
mask = 0b11111100
a += 5
b -= 5</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/n-forest.svg" alt="Forest of n">

*Offspring*

<img src="figures/parameter-mutation-float-forest.svg" alt="Forest of parameter-mutation-float">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/n-lgp.svg" alt="LGP of n"></td><td valign="top"><img src="figures/parameter-mutation-float-lgp.svg" alt="LGP of parameter-mutation-float"></td></tr>
</table>

### parameter_mutation_array

Changes an array of symbols: each element is drawn again with probability `strength`.

Here, with `strength=0.3`, one bit of the mask changes.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845]
mask = 0b11111100
a += 5
b -= 5</pre></td><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845]
mask = 0b11011100
a += 5
b -= 5</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/n-forest.svg" alt="Forest of n">

*Offspring*

<img src="figures/parameter-mutation-array-forest.svg" alt="Forest of parameter-mutation-array">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/n-lgp.svg" alt="LGP of n"></td><td valign="top"><img src="figures/parameter-mutation-array-lgp.svg" alt="LGP of parameter-mutation-array"></td></tr>
</table>

### parameter_mutation_float_array

Changes an array of floats. With `strength` below 1, all the elements take a normal step, with a single self-adapting standard deviation.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845]
mask = 0b11111100
a += 5
b -= 5</pre></td><td valign="top"><pre>x = 0.84
w = [0.5692038748222122, 0.8022650611681835]
mask = 0b11111100
a += 5
b -= 5</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/n-forest.svg" alt="Forest of n">

*Offspring*

<img src="figures/parameter-mutation-float-array-forest.svg" alt="Forest of parameter-mutation-float-array">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/n-lgp.svg" alt="LGP of n"></td><td valign="top"><img src="figures/parameter-mutation-float-array-lgp.svg" alt="LGP of parameter-mutation-float-array"></td></tr>
</table>

### parameter_mutation_choice

Changes a choice parameter, i.e., one of a fixed list of values. With `strength` below 1, the values close to the current one in the list are more likely.

Here the register of the `inc` in the body goes from `dx` to `ax`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>mov cx, 28
n4:
inc ax
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/parameter-mutation-choice-forest.svg" alt="Forest of parameter-mutation-choice">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/parameter-mutation-choice-lgp.svg" alt="LGP of parameter-mutation-choice"></td></tr>
</table>

### parameter_mutation_shared

Changes a shared parameter. All its instances in the individual have the same value, so they all change together.

Here both `a +=` and `b -=` go from 5 to 2.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845]
mask = 0b11111100
a += 5
b -= 5</pre></td><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845]
mask = 0b11111100
a += 2
b -= 2</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/n-forest.svg" alt="Forest of n">

*Offspring*

<img src="figures/parameter-mutation-shared-forest.svg" alt="Forest of parameter-mutation-shared">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/n-lgp.svg" alt="LGP of n"></td><td valign="top"><img src="figures/parameter-mutation-shared-lgp.svg" alt="LGP of parameter-mutation-shared"></td></tr>
</table>

### parameter_mutation_structural

Changes a reference of any kind: local, global, or frame parameter. It draws among the candidates of the three operators below.

Here the `call` is picked: it gets a new procedure, and the old one, no longer used, disappears.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 83
inc bx
mov cx, 14
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/parameter-mutation-structural-forest.svg" alt="Forest of parameter-mutation-structural">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/parameter-mutation-structural-lgp.svg" alt="LGP of parameter-mutation-structural"></td></tr>
</table>

### parameter_mutation_local_reference

Changes the target of a local reference, among the siblings that the parameter allows. With `strength` below 1, the targets close to the current one are more likely.

Here `jnz` jumps one instruction further back, and the label moves.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>n3:
mov cx, 28
inc dx
jnz n3
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/parameter-mutation-local-reference-forest.svg" alt="Forest of parameter-mutation-local-reference">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/parameter-mutation-local-reference-lgp.svg" alt="LGP of parameter-mutation-local-reference"></td></tr>
</table>

### parameter_mutation_global_reference

Changes the target of a global reference: another existing target, or, according to the `creative_zeal` of the parameter, a new one.

Here `call` gets a new procedure, and the old one disappears.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
inc dx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/parameter-mutation-global-reference-forest.svg" alt="Forest of parameter-mutation-global-reference">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/parameter-mutation-global-reference-lgp.svg" alt="LGP of parameter-mutation-global-reference"></td></tr>
</table>

### parameter_mutation_frame

Changes a frame parameter. With `strength` 1, it gets a new random tree, or shares an existing one; with a lower `strength`, a few parameters or alternatives of a copy of the tree are changed.

Here the block of the `if` is replaced.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov ax, 17
if dx {
mov dx, 97
inc dx
}
halt</pre></td><td valign="top"><pre>mov ax, 17
if dx {
inc ax
mov dx, 18
}
halt</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/d-forest.svg" alt="Forest of d">

*Offspring*

<img src="figures/parameter-mutation-frame-forest.svg" alt="Forest of parameter-mutation-frame">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/d-lgp.svg" alt="LGP of d"></td><td valign="top"><img src="figures/parameter-mutation-frame-lgp.svg" alt="LGP of parameter-mutation-frame"></td></tr>
</table>

### parameter_mutation_any

Changes one parameter of any kind, counters and alternatives included.

Here the parameter drawn is the register of the `mov` in the procedure, which goes from `ax` to `dx`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov dx, 32
inc cx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/a-forest.svg" alt="Forest of a">

*Offspring*

<img src="figures/parameter-mutation-any-forest.svg" alt="Forest of parameter-mutation-any">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/a-lgp.svg" alt="LGP of a"></td><td valign="top"><img src="figures/parameter-mutation-any-lgp.svg" alt="LGP of parameter-mutation-any"></td></tr>
</table>

## Crossovers (2+ parents)

All the built-in crossovers take two parents and return two offspring; an offspring equal to a parent is dropped. All the examples cross the same two programs.

Each crossover comes in four [variants](#crossover-variants-_exact-_approx_1-_approx_2-_any), which differ in how much two bunches, or two nodes, must have in common to be exchanged. The examples use `_exact`.

### macro_bunch_swap

Swaps the macros in a random position that both bunches have, then, according to `strength`, in further positions. The sizes of the bunches do not change.

Here, with `strength=0.3`, only the second position is swapped: `inc dx` and `mov cx, 17`.

The example uses `macro_bunch_swap_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>inc cx
mov cx, 17
inc ax
call n10
halt
n10:
mov cx, 39
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
mov cx, 17
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>inc cx
inc dx
inc ax
call n10
halt
n10:
mov cx, 39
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

### macro_bunch_one_cut_equal

For two bunches of the same size, draws one cut, the same for both, and exchanges the tails.

Here the bunches are cut in the middle: each offspring has the first two instructions of one parent and the last two of the other. The `call` moves to the other body and keeps its procedure, copied from the parent it comes from.

The example uses `macro_bunch_one_cut_equal_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>inc cx
mov cx, 17
inc ax
call n10
halt
n10:
mov cx, 39
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
inc dx
inc ax
call n10
halt
n10:
mov cx, 39
ret</pre></td><td valign="top"><pre>inc cx
n4:
mov cx, 17
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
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

### macro_bunch_one_cut_different

Draws a cut in each bunch, independently, and exchanges the tails. The bunches may change size, within their limits.

Here the first offspring takes the first three instructions of parent 1 and the last three of parent 2; the second one gets the rest, and is only two instructions long.

The example uses `macro_bunch_one_cut_different_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>inc cx
mov cx, 17
inc ax
call n10
halt
n10:
mov cx, 39
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
mov cx, 17
inc ax
call n12
halt
n12:
mov cx, 39
ret</pre></td><td valign="top"><pre>inc cx
call n8
halt
n8:
mov ax, 32
inc cx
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

### macro_bunch_two_cut

Draws two cuts in each bunch and exchanges the segments between them, which may have different lengths.

Here the two instructions `inc dx`, `jnz` of parent 1 are exchanged with the single `mov cx, 17` of parent 2. The `jnz` still jumps to the instruction before it.

The example uses `macro_bunch_two_cut_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>inc cx
mov cx, 17
inc ax
call n10
halt
n10:
mov cx, 39
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
mov cx, 17
call n9
halt
n9:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>inc cx
n4:
inc dx
jnz n4
inc ax
call n11
halt
n11:
mov cx, 39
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

### macro_bunch_uniform

For two bunches of the same size, each position of the first offspring takes the macro of the second parent with probability `strength / 2`, and the second offspring takes the other one.

The example uses `macro_bunch_uniform_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>inc cx
mov cx, 17
inc ax
call n10
halt
n10:
mov cx, 39
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>inc cx
inc dx
inc ax
call n10
halt
n10:
mov cx, 39
ret</pre></td><td valign="top"><pre>mov cx, 28
n4:
mov cx, 17
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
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

### swap_frame

Exchanges a whole subtree between the two parents. The node may be a frame, a whole bunch, or a single macro with parameters. The references follow: those inside the subtree keep their targets, and those from outside to the old root reach the new one.

Here the two procedures are exchanged: each `call` now runs the procedure of the other parent, and the bodies do not change.

The example uses `swap_frame_exact`.

**Dump**

<table>
<tr><th>Parent 1</th><th>Parent 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov ax, 32
inc cx
ret</pre></td><td valign="top"><pre>inc cx
mov cx, 17
inc ax
call n10
halt
n10:
mov cx, 39
ret</pre></td></tr>
</table>

<table>
<tr><th>Offspring 1</th><th>Offspring 2</th></tr>
<tr><td valign="top"><pre>mov cx, 28
n4:
inc dx
jnz n4
call n10
halt
n10:
mov cx, 39
ret</pre></td><td valign="top"><pre>inc cx
mov cx, 17
inc ax
call n10
halt
n10:
mov ax, 32
inc cx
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
