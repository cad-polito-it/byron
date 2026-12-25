# Mutations by Example

A mutation clones its parent and changes the clone: it works on the genotype, i.e., the syntactic tree (the *forest* in the figures) and its references, and the phenotype, i.e., the text (the *dump*), changes as a consequence. This page shows what each built-in mutation of Byron does; the [Genetic Operators](../operators.md) page is the reference, with the abort conditions and the ignored arguments. See also the pages of [initializers](initializers), which explains the three views of an individual and the grammar of the toy programs, and of [crossovers](crossovers).

Most examples start from the program `a`, generated on the page of [initializers](initializers). The others need a different grammar, or a different individual:

* a second toy program with two `call` and two procedures, for the global references;
* an individual with a float, a float array, an array of bits, and three instances of the same shared parameter;
* an individual with alternatives of macros (`inc` or `dec`), of parameters (a register or a number after `push`), and of frames (a loop or a test);
* a frame bunch of four blocks, for `shuffle_frame`;
* an individual with a macro whose body is a frame parameter.

## add_macro_to_bunch

Picks a macro bunch that is not full, creates a macro of one of the types in its pool, with random parameters, and inserts it at a random position. It aborts if no bunch can grow.

Here a second `call` enters the body. It shares the procedure of the first one, and `jnz` keeps its target.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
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
ret</pre></td><td valign="top"><pre>call n13
call n13
mov cx, 76
n6:
add bx, bx
jnz n6
dec cx
inc cx
halt
n13:
inc dx
dec dx
mov cx, 79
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

## remove_macro_from_bunch

Picks a macro bunch above its minimum size and removes one of its macros, among those that no reference targets. With `strength` below 1, only the macros of the least common types are candidates. It aborts if no bunch can shrink, or if it holds no removable macro.

Here `mov cx, 76` leaves the body. `add bx, bx` could not: it is the target of `jnz`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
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
ret</pre></td><td valign="top"><pre>call n11
n4:
add bx, bx
jnz n4
dec cx
inc cx
halt
n11:
inc dx
dec dx
mov cx, 79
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

## shuffle_macrobunch

Picks a macro bunch with at least two macros and swaps two of them; a higher `strength` makes further swaps more likely, up to one less than the size of the bunch. Only the order changes: macros, parameters and references stay as they are.

It aborts if a local reference ends up outside its legal targets, e.g., a backward-only jump now pointing forward.

Here several swaps move most of the six instructions of the body. `jnz` still follows its target.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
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
ret</pre></td><td valign="top"><pre>dec cx
call n12
n5:
add bx, bx
mov cx, 76
jnz n5
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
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

## shuffle_frame

The same as `shuffle_macrobunch`, one level up: it swaps children of a frame that may trade places, i.e., any two children of a frame bunch, or two children of the same class of a sequence. The subtrees are moved as a whole.

The grammar of this example is a bunch of exactly four blocks:

```python
loop = byron.g.sequence(['repeat', inc, 'until zero'])
test = byron.g.sequence(['if zero', dec, 'endif'])
program = byron.g.sequence([byron.g.bunch([loop, test], size=4), 'halt'])
```

Here all four blocks change place, each with its content.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>repeat
inc ax
until zero
if zero
dec dx
endif
if zero
dec cx
endif
repeat
inc bx
until zero
halt</pre></td><td valign="top"><pre>if zero
dec cx
endif
repeat
inc ax
until zero
repeat
inc bx
until zero
if zero
dec dx
endif
halt</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/f-forest.svg" alt="Forest of f">

*Offspring*

<img src="figures/shuffle-frame-forest.svg" alt="Forest of shuffle-frame">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/f-lgp.svg" alt="LGP of f"></td><td valign="top"><img src="figures/shuffle-frame-lgp.svg" alt="LGP of shuffle-frame"></td></tr>
</table>

## macro_alternative_mutation

Picks an alternative of macros and gives it another of its forms, with new random parameters. The node keeps its place and its number, so the references to it survive, unless they do not accept the new form.

Here the alternative `inc {r}` or `dec {r}` becomes a `dec`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>push ax
inc dx
push 70
repeat
dec bx
until zero
dec bx
push 69</pre></td><td valign="top"><pre>push ax
dec cx
push 70
repeat
dec bx
until zero
dec bx
push 69</pre></td></tr>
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

## frame_alternative_mutation

Picks an alternative of frames, such as a rule of a `bnf`, and replaces its subtree with a new one, of another form. The references into the old subtree get a new target.

Here the loop `repeat` … `until zero` becomes the test `if zero` … `endif`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>push ax
inc dx
push 70
repeat
dec bx
until zero
dec bx
push 69</pre></td><td valign="top"><pre>push ax
inc dx
push 70
if zero
inc cx
endif
dec bx
push 69</pre></td></tr>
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

## parameter_alternative_mutation

Picks an alternative of parameters and turns it into a parameter of another kind, with a random value. The other parameters of the macro do not change.

Here the register after the first `push` becomes a number.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>push ax
inc dx
push 70
repeat
dec bx
until zero
dec bx
push 69</pre></td><td valign="top"><pre>push 32
inc dx
push 70
repeat
dec bx
until zero
dec bx
push 69</pre></td></tr>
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

## Parameter mutations

A parameter mutation changes the value of one parameter, and leaves the syntactic tree to the other operators (references excepted, since a new target may add or remove a whole subtree).

### Specializing functions

All parameter mutations do the same thing: clone the parent, pick one parameter at random, and ask it to mutate. They differ only in *which* parameters are candidates. So there is a single generic function, [`_parameter_mutation`](../src/operators/mutations/_parameter_mutation.md), with an argument for what varies, the type of the parameter. In short:

```python
def _parameter_mutation(parent, strength, parameter):
    offspring = parent.clone
    candidates = ...  # all the parameters of the offspring that are instances of `parameter`
    rrandom.choice(candidates).mutate(strength=strength)
    return [offspring]
```

An operator, however, takes only the parents and the `strength`. Each one is therefore a *specialization* of the generic function, i.e., a new function with `parameter` already fixed. A factory, [`_make_parameter_mutation`](../src/operators/mutations/_make_parameter_mutation.md), writes it:

```python
def _make_parameter_mutation(parameter, name):
    def operator(parent, strength=1.0):
        return _parameter_mutation(parent, strength=strength, parameter=parameter)

    operator.__name__ = operator.__qualname__ = name
    return genetic_operator(num_parents=1)(operator)
```

The specializations are not even listed: when `mutations.py` is imported, one is created for each class `Parameter<Name>ABC` of `byron.classes.parameter`, plus `parameter_mutation_any` for all of them. Each specialization is a full operator, with its own name and its own statistics, so the evolutionary algorithm learns which kind of parameter is worth changing.

The *how* is specialized too, in the classes: each kind of parameter has its own `mutate(strength)`. With the default `strength` of 1, the new value is usually drawn from scratch; with a lower one, it stays close to the old one, in a way that depends on the kind. A parameter mutation aborts if the individual has no parameter of its kind, or if the value does not change.

The [crossovers](crossovers#variants-_exact-_approx_1-_approx_2-_any) use the same idea.

### parameter_mutation_integer

Changes an integer parameter. With `strength` below 1, the value creeps: it takes a step of 1, up or down, and keeps going in the same direction with probability `strength` at each further step.

Here the number of the `mov` in the body goes from 76 to 72.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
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
ret</pre></td><td valign="top"><pre>call n12
mov cx, 72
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
w = [0.7579544029403025, 0.420571580830845, 0.25891675029296335, 0.5112747213686085]
mask = 0b1111001001010011
a += 9
b -= 9
c ^= 9</pre></td><td valign="top"><pre>x = 0.76
w = [0.7579544029403025, 0.420571580830845, 0.25891675029296335, 0.5112747213686085]
mask = 0b1111001001010011
a += 9
b -= 9
c ^= 9</pre></td></tr>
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

Changes an array of symbols: each element is drawn again with probability `strength`. A drawn symbol may be equal to the old one.

Here, with `strength=0.3`, a few of the sixteen bits of the mask change.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845, 0.25891675029296335, 0.5112747213686085]
mask = 0b1111001001010011
a += 9
b -= 9
c ^= 9</pre></td><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845, 0.25891675029296335, 0.5112747213686085]
mask = 0b1110001010000011
a += 9
b -= 9
c ^= 9</pre></td></tr>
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
w = [0.7579544029403025, 0.420571580830845, 0.25891675029296335, 0.5112747213686085]
mask = 0b1111001001010011
a += 9
b -= 9
c ^= 9</pre></td><td valign="top"><pre>x = 0.84
w = [0.5692038748222122, 0.8022650611681835, 0.06310682188770933, 0.11791870367106105]
mask = 0b1111001001010011
a += 9
b -= 9
c ^= 9</pre></td></tr>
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

Here the register of the `inc` in the body goes from `cx` to `ax`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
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
ret</pre></td><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc ax
halt
n12:
inc dx
dec dx
mov cx, 79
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

Here `a +=`, `b -=` and `c ^=` go from 9 to 2.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845, 0.25891675029296335, 0.5112747213686085]
mask = 0b1111001001010011
a += 9
b -= 9
c ^= 9</pre></td><td valign="top"><pre>x = 0.84
w = [0.7579544029403025, 0.420571580830845, 0.25891675029296335, 0.5112747213686085]
mask = 0b1111001001010011
a += 2
b -= 2
c ^= 2</pre></td></tr>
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

Changes a reference of any kind: local, global, or frame parameter. It draws among the candidates of the three operators below: the generic function accepts them all, since their classes share the base `ParameterStructuralABC`.

Here the second `call` is picked: it gets a new procedure, and the old one, no longer used, disappears.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>call n11
call n16
mov dx, 80
dec cx
dec cx
halt
n11:
add cx, ax
mov cx, 9
ret
n16:
mov bx, 38
add bx, ax
ret</pre></td><td valign="top"><pre>call n11
call n16
mov dx, 80
dec cx
dec cx
halt
n11:
add cx, ax
mov cx, 9
ret
n16:
dec dx
add cx, dx
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/e-forest.svg" alt="Forest of e">

*Offspring*

<img src="figures/parameter-mutation-structural-forest.svg" alt="Forest of parameter-mutation-structural">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/e-lgp.svg" alt="LGP of e"></td><td valign="top"><img src="figures/parameter-mutation-structural-lgp.svg" alt="LGP of parameter-mutation-structural"></td></tr>
</table>

### parameter_mutation_local_reference

Changes the target of a local reference, among the siblings that the parameter allows. With `strength` below 1, the targets close to the current one are more likely.

Here `jnz` jumps two instructions further back, and the label moves.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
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
ret</pre></td><td valign="top"><pre>n3:
call n12
mov cx, 76
add bx, bx
jnz n3
dec cx
inc cx
halt
n12:
inc dx
dec dx
mov cx, 79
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

Here one of the two `call` moves to the procedure of the other one, and its old procedure disappears.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>call n11
call n16
mov dx, 80
dec cx
dec cx
halt
n11:
add cx, ax
mov cx, 9
ret
n16:
mov bx, 38
add bx, ax
ret</pre></td><td valign="top"><pre>call n11
call n11
mov dx, 80
dec cx
dec cx
halt
n11:
mov bx, 38
add bx, ax
ret</pre></td></tr>
</table>

**Forest**

*Parent*

<img src="figures/e-forest.svg" alt="Forest of e">

*Offspring*

<img src="figures/parameter-mutation-global-reference-forest.svg" alt="Forest of parameter-mutation-global-reference">

**LGP**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><img src="figures/e-lgp.svg" alt="LGP of e"></td><td valign="top"><img src="figures/parameter-mutation-global-reference-lgp.svg" alt="LGP of parameter-mutation-global-reference"></td></tr>
</table>

### parameter_mutation_frame

Changes a frame parameter. With `strength` 1, it gets a new random tree, or shares an existing one; with a lower `strength`, a few parameters or alternatives of a copy of the tree are changed.

Here the block of the `if` is replaced.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
<tr><td valign="top"><pre>mov ax, 7
if bx {
inc cx
mov bx, 32
dec ax
}
halt</pre></td><td valign="top"><pre>mov ax, 7
if bx {
inc dx
mov dx, 60
inc bx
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

Changes one parameter of any kind, counters and alternatives included: it is the generic function specialized with `ParameterABC`, the base of all parameters.

Here the parameter drawn is the register of the `dec` in the procedure, which goes from `dx` to `cx`.

**Dump**

<table>
<tr><th>Parent</th><th>Offspring</th></tr>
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
ret</pre></td><td valign="top"><pre>call n12
mov cx, 76
n5:
add bx, bx
jnz n5
dec cx
inc cx
halt
n12:
inc dx
dec cx
mov cx, 79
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
