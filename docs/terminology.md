# Byron Terminology

This note explains the terms used in Byron's code, documentation, and examples. Examples refer to the scripts in `examples/demos`; factories are called through the `byron.g` alias (`byron.grammar`).

## The Big Picture

The user describes the programs Byron may generate with a **grammar** (`byron.grammar`, alias `byron.g`). The grammar is a set of rules, and consists of **constraints** and **checks**. The constraints say how a program is built: They are expressed by **macros**, which hold text, and **frames**, which group macros and other frames. The outermost frame is the **top frame**, and it is what an evolutionary algorithm (EA) receives. The checks are tests on a finished individual: an individual that fails one is discarded.

Byron then builds **individuals** from the constraints and keeps those that pass the checks. The **genotype** of an individual is a **syntactic tree**, whose nodes are instances of frames and macros, together with the references between its nodes. Its **phenotype** is the text dump, obtained by writing the macros of the tree one after the other. An **evaluator** turns the phenotype into a **fitness**, and the EA improves a **population** of individuals with **genetic operators**.

The grammar was called the *instruction library* in MicroGP2 and MicroGP3, which had no checks and more limited constraints, and the *framework* (`byron.framework`, alias `byron.f`) in Byron until 25-Dec-2026. The syntactic tree was called the *structure tree*, and its `SYNTAX` edges `FRAMEWORK` edges.

A key point: The factories of the grammar (`byron.g.macro`, `byron.g.sequence`, …) return new *classes*, not objects. The constraints are therefore classes: Byron instantiates them when it builds an individual, one instance per node.

```python
op = byron.g.macro('movl ${val:#x}, %eax', val=byron.g.integer_parameter(0, 2**32))
core = byron.g.bunch(op, size=(10, 50 + 1))
top_frame = byron.g.sequence([prologue, core, epilogue])
```

Here `op` is a macro class, `core` a frame class, and `top_frame` the top frame (`examples/demos/gcc/library_x86_64.py`).

## Grammar, Syntactic Tree, Text

The three words come from linguistics, and should not be confused: the grammar is what *may* be generated, a syntactic tree is how *one* program was generated, and the text is what the program looks like.

| Byron | Linguistics | Computer science |
|---|---|---|
| grammar | generative grammar | formal grammar |
| frame | syntactic category, such as a noun phrase | nonterminal symbol |
| macro, with the values of its parameters | word | terminal symbol |
| top frame | sentence, the initial symbol *S* | start symbol |
| syntactic tree (genotype) | syntactic tree, or *phrase marker* | derivation tree, or parse tree |
| text dump (phenotype) | the sentence, as a string of words | yield of the tree: its leaves, in order |
| all the possible dumps | language | formal language |

In the work of Chomsky ([*Syntactic Structures*](https://en.wikipedia.org/wiki/Syntactic_Structures), 1957) a generative grammar is a finite set of rules that generates all the sentences of a language, and a tree describes the structure that the rules give to one of them. The frames of Byron are such rules: [`sequence`](src/grammar/frame/sequence.md), [`alternative`](src/grammar/frame/alternative.md) and [`bnf`](src/grammar/bnf/bnf.md) are the productions of a [context-free grammar](https://en.wikipedia.org/wiki/Context-free_grammar), and a [`bunch`](src/grammar/frame/bunch.md) is a repetition, as in the extended Backus–Naur form.

The analogy has limits:

- **The genotype is more than a tree.** References connect nodes far apart in the syntactic tree, such as a jump and its target. They are stored as `LINK` edges, so the data structure that holds the genotype, the **genome**, is a multigraph.
- **The grammar is more than context-free.** References depend on the rest of the program, and checks such as `max_instances` look at the whole individual: they discard finished trees, like the *filters* that linguists add to the rules.
- **Generation is random.** A grammar only tells which programs are legal; Byron also draws one, with probabilities that depend on the frames.
- **Genotype and phenotype are terms of biology**, not of linguistics. Using the tree as genotype and the text as phenotype is common in *grammar-guided genetic programming*. In *grammatical evolution*, instead, the genotype is a string of integers that selects the rules.

## Syntactic Elements

**Syntactic element (SElement).** The common ancestor of macros and frames ([`src/byron/classes/selement.py`](files.md#byron.classes.selement)). Each class created by a factory gets a unique ID (`BYRON_CLASS_ID`) and a readable name (`BYRON_CLASS_NAME`, such as `User#3` or `MacroBunch#2`). An SElement class compares equal to its ID or its custom name, so a frame can be referred to by a string.

**Name.** A frame factory accepts `name='...'`, which becomes the custom ID of the class (eg. `name='function'` in `examples/demos/golang/golang.py`). A macro can't take `name=` because every keyword argument of [`macro()`](src/grammar/macro/macro.md) is a parameter, so macros are named with `baptize()`: `main_prologue.baptize('prologue')`.

## Macros

**Macro.** The atomic element of the grammar: a fragment of text, possibly with **parameters** in curly braces, rendered with `str.format()` (`byron.g.macro`). The format mini-language works, so `{val:#x}` prints an integer in hexadecimal. Literal braces are doubled ({% raw %}`'func f() uint64 {{'`{% endraw %}), or the macro is created with `safe_format=True`, which leaves unknown `{placeholders}` alone (useful for JSON). A string used in place of a macro, eg. in a `sequence`, is cast to a macro with `safe_format=True`, so its braces are written as they are ({% raw %}`'func f() uint64 {'`{% endraw %}).

- A macro without parameters is a constant piece of text; its default name is `Fixed#`. Prologues and epilogues are typical examples.
- Wherever a factory needs a macro (the elements of `sequence`, `alternative`, and `bnf`, the pool of `bunch`), a string is accepted and cast by [`byron.g.as_macro`](src/grammar/macro/as_macro.md) to a fixed macro named `Auto#`, a valid target of global references like any other macro; `byron.g.MaybeMacro` is the type of such arguments, a macro class or a string. The string target of [`global_reference`](src/grammar/parameter_structural_global/global_reference.md) and [`frame_parameter`](src/grammar/parameter_structural_global/frame_parameter.md) is not cast: It is the name of an element.
- A macro with parameters has the default name `User#`.
- In the genotype each macro instance is a node of type `MACRO`, and the values of its parameters are stored in the node.

**MacroZero.** The macro in node 0 (`NODE_ZERO`) of every individual, the root of the genotype. It writes the "Automagically written by Byron" comment at the top of the phenotype.

**Info.** A ready-made macro that writes a comment with the versions of Byron, Python, and NetworkX, and the system details ([`byron.g.Info`](src/classes/readymade_macros/Info.md)).

## Frames

**Frame.** A container that groups other elements ([`src/byron/classes/frame.py`](files.md#byron.classes.frame)). A frame produces no text of its own, except for the optional `_text_before_frame`/`_text_after_frame`. In the genotype a frame is a node of type `FRAME`, and its children are the nodes of the elements it contains. All frame factories accept `name`, `max_instances`, and `extra_parameters`.

**Sequence.** [`byron.g.sequence([a, b, c])`](src/grammar/frame/sequence.md): a frame containing the given elements, always all of them and always in that order. A string in the list becomes a constant macro. The default name is `FrameSequence#`, or `SingleFrame#` when the list has one element. Most top frames are sequences, eg. `sequence([prologue, core, epilogue])`.

**Alternative.** [`byron.g.alternative([a, b])`](src/grammar/frame/alternative.md), or `a | b`: an element that takes exactly one of the given **forms**, picked at random with equal probability. It is of the same kind as its forms (see [A Notation for Frames](notation.md)):

- **Frame alternative** ([`FrameAlternative`](src/classes/frame/FrameAlternative.md)): at least one form is a frame, and the others may be macros. The default name is `FrameAlternative#`.
- **Macro alternative** ([`MacroAlternative`](src/classes/macro/MacroAlternative.md)): all the forms are macros, and the alternative is a macro, a single node of the genotype. The default name is `MacroAlternative#`.
- **Parameter alternative** ([`ParameterAlternative`](src/classes/parameter/ParameterAlternative.md)): all the forms are parameters, and the alternative is a parameter, eg. `macro('mov {x}', x=register | number)`. Its mutation draws a form with probability equal to the strength: A form other than the current one starts from a random value; otherwise, the current parameter mutates.

**Bunch.** [`byron.g.bunch(pool, size=...)`](src/grammar/frame/bunch.md): a frame containing a variable number of elements, each drawn at random from the `pool`. It is the usual way to describe the body of a program, a list of instructions of unknown length.

- `size=n` means exactly `n` elements. `size=(min, max)` is a half-open range: from `min` to `max - 1` elements (Byron warns if the range admits a single value). `size=(min, max, initial)` fixes the number of elements at creation to `initial`, while mutations may still change it within `[min, max)`. Generation and mutations respect the size, and a check verifies it.
- `weights` makes some elements of the pool more likely: `bunch([imath, vmath, call], weights=(3, 3, 1), size=(2, 20))` draws a call one time in seven.
- `separator` is a string written between consecutive elements (eg. `', '`).
- **Macro bunch** ([`MacroBunch`](src/classes/frame/MacroBunch.md)): a bunch whose pool contains only macros, by far the most common case. Mutations can add and remove its macros, and a global reference can grow it to create a new target.
- **Frame bunch** ([`FrameBunch`](src/classes/frame/FrameBunch.md)): a bunch whose pool contains only frames. A pool may list both macros and frames, but a bunch never mixes them: Byron wraps each macro of such a pool in a sequence of one macro, and the result is a frame bunch.
- The default name depends on the size: `SingleMacro#` (or `SingleFrame#`) when `size=1`, `MacroArray#` (or `FrameArray#`) when the size is fixed, `MacroBunch#` (or `FrameBunch#`) otherwise.

**BNF.** [`byron.g.bnf([[...], [...]])`](src/grammar/bnf/bnf.md): a frame describing one derivation rule of a Backus–Naur form. The outer list holds the alternatives, and each inner list is a sequence; internally it is an alternative of sequences. It is the only factory allowing recursion, through the placeholder **[`SELF`](src/classes/readymade_frames/SELF.md)**, which stands for the rule being defined:

```python
term = byron.g.alternative([var, num])
expr = byron.g.bnf([[term], [op, SELF, SELF]])  # <expr> ::= <term> | <op> <expr> <expr>
```

A rule like `expr`, with two `SELF` in one alternative, can grow very large: `bnf(..., depth_limit=20)` limits how many instances of the rule may be nested in each other; unrolling the rule any deeper fails, and the attempt is retried.

**max_instances.** The maximum number of nodes of a frame class in one individual. `examples/demos/golang/golang.py` sets `max_instances=1` on the top frame so that it appears only once. Only a check enforces it: The generator does not avoid exceeding the limit, so individuals that exceed it are built and then discarded.

**force_parent.** Global references create instances whose trees hang from node 0; `element.force_parent(frame)` makes the trees of the class of `element` appear in the phenotype under the given frame, after its children. It changes only the dump, not the genome. It is not needed for macros: A global reference never hangs a new macro from node 0, but adds it to a bunch that can hold it.

## Parameters

**Parameter.** A variable element of a macro ([`src/byron/classes/parameter.py`](files.md#byron.classes.parameter)). A parameter has a value, and it can be mutated: The mutation strength decides how far the new value may be from the old one. Ranges are half-open: [`integer_parameter(0, 256)`](src/grammar/parameter/integer_parameter.md) goes from 0 to 255.

- `integer_parameter(min_, max_)`: an integer in `[min_, max_)`. It mutates by a *creep*: a push of ±1, repeated while a random draw is below the strength.
- [`float_parameter(min_, max_, sigma=0.8)`](src/grammar/parameter/float_parameter.md): a float in `[min_, max_)`. It mutates as in an *evolution strategy* (ES): Each instance has its own standard deviation, sigma, which is multiplied by `exp(strength · N(0, 1))` before the value takes a normal step of that sigma, so that the step size adapts itself.
- [`choice_parameter([...])`](src/grammar/parameter/choice_parameter.md): one element from a fixed list, such as an opcode or a register name.
- [`array_parameter(symbols, length, sep=None)`](src/grammar/parameter/array_parameter.md): a fixed-length string of symbols, eg. `array_parameter('01', 16)` for a 16-bit string in OneMax. With a `range` as `symbols`, it is a list of integers separated by `sep` (default a space).
- [`float_array_parameter(min_, max_, length, sep=' ', sigma=0.8)`](src/grammar/parameter/float_array_parameter.md): a fixed-length list of floats in `[min_, max_)`, separated by `sep`. It mutates as a float parameter, with one sigma for all the elements, which all move.
- [`counter_parameter()`](src/grammar/parameter/counter_parameter.md): a value that increments at each mutation.
- `P1 | P2`: a parameter that is either `P1` or `P2` (see **Alternative** above).
- A string used in place of a parameter, eg. `macro('mov {x}', x='ax')`, is cast by [`byron.g.as_parameter`](src/grammar/parameter/as_parameter.md) to a parameter with that fixed value.

**Structural parameter.** A parameter whose value is another node of the individual, rendered as that node's name (eg. `n12`). It creates a `LINK` edge in the genotype. Branches, jumps and calls use structural parameters.

**Local reference.** [`byron.g.local_reference(backward=True, loop=True, forward=True)`](src/grammar/parameter_structural_local/local_reference.md): a reference to a sibling node, ie. another child of the same frame, such as an instruction in the same bunch. The three flags allow targets before the node, the node itself, and targets after it. `local_reference(backward=True, loop=False, forward=True)` is a branch that can't jump to itself (`examples/demos/mips/library_mips.py`).

**Global reference.** [`byron.g.global_reference(target_frame, creative_zeal=1, first_macro=None)`](src/grammar/parameter_structural_global/global_reference.md): a reference to a macro anywhere in the individual. If `target_frame` is a frame (a class or its name), the target is any macro that lies inside a frame of that type; if it is a macro, such as a variable declaration, the target is any macro of that class. A name can refer to a frame that is not defined yet, including the frame that contains the reference: in `examples/demos/golang/golang.py`, `global_reference('function', ...)` lets helper functions call helper functions, themselves included.

- `first_macro=True` restricts the targets to the first macro of each instance of the frame, eg. the entry point of a function (`sub=global_reference(subs, first_macro=True)` in `examples/demos/golang/golang.py`); `first_macro=False` allows any macro inside it, eg. a jump target. The default, `None`, is `True` for a frame and means nothing for a macro. These are the only restrictions: Every macro is a valid target, including those cast from strings.
- `creative_zeal` lets the reference create a new target instead of picking an existing one. An integer `N` adds `N` "creation slots" to the candidate targets; a float `p` forces a creation with probability `p`. For a frame, a creation adds a macro to a macro bunch inside the target frame if one can grow; otherwise it builds a new instance of the target frame, eg. a new function, attached to node 0. For a macro, a creation adds it to a macro bunch of the individual whose pool contains it, eg. the bunch of the declarations; if there is none, or all are full, the reference fails, and so does the creation of the individual. The grammar must therefore put the macro in a bunch, eg. [`byron.g.sequence([byron.g.bunch([variable], size=(1, 10)), body])`](src/grammar/frame/sequence.md); `global_reference` shows a friendly hint while no bunch holds the macro; one may still be defined later.
- With a macro as target, `first_macro` must not be `True` (a paranoia check): Every macro is an instance of its own.

**Shared parameter.** [`byron.g.make_shared_parameter(parameter)`](src/grammar/shared/make_shared_parameter.md): a parameter whose value is shared by all its occurrences in an individual; each individual has its own value, and the first occurrence, the owner, is the only one that changes it.

## Checks

**Check.** A test that a node of an individual must pass. Each SElement class has a tuple of checks (`NODE_CHECKS`), added with `add_node_check(function)`; each function receives a [`NodeReference`](src/classes/node_reference/NodeReference.md) and returns a boolean. [`Individual.valid`](src/classes/individual/Individual.md) is true only if every node passes all the checks of its class. Individuals that fail are discarded when they are created and when an operator produces them.

The factories add these checks themselves:

- every macro: each parameter holds a valid value ([`_check_parameters`](src/grammar/macro/_check_parameters.md));
- every bunch: the number of children is in the `size` range ([`_check_out_degree`](src/grammar/frame/_check_out_degree.md));
- every frame with `max_instances`: the individual has no more nodes of that class than the limit ([`_check_instances_number`](src/grammar/frame/_check_instances_number.md)).

Checks are not the paranoia checks: They decide whether an individual is valid, and they also run under `-O`.

## Extra Parameters and Options

**Extra parameter.** A value used when writing the phenotype, not evolved. Its name starts with an underscore. It can be given as a keyword argument of any macro or frame factory (eg. [`macro('...', _label='')`](src/grammar/macro/macro.md), [`sequence([...], _order=1)`](src/grammar/frame/sequence.md)), or through `extra_parameters={...}` on a frame, and it applies to the element and to everything below it in the syntactic tree (see **Edges**, below). Any other unexpected keyword of a frame factory fails a paranoia check. Defaults live in `DEFAULT_EXTRA_PARAMETERS` ([`src/byron/global_symbols.py`](files.md#byron.global_symbols)); they can be changed for the whole run with [`byron.g.set_global_parameter('_comment', '//')`](src/grammar/defaults/set_global_parameter.md), or per population with `population_extra_parameters` in the EAs.

- `_comment`: the comment token of the target language (default `;`).
- `_label`: the text written before a node that is the target of a reference (default `'{_node}:\n'`). Set it to `''` when the macro writes its own label, as the subroutine prologues in `examples/demos/mips` and `examples/demos/riscv` do with `{_node}:`.
- `_text_before_macro`, `_text_after_macro` (default a newline), `_text_before_frame`, `_text_after_frame`, `_text_before_node`, `_text_after_node`: text written around each element. For example, `_text_after_macro=''` writes an expression on one line.
- `_order`: the place of the element among its siblings in every new individual, in which the wrapper of the genetic operators sorts the siblings with `byron.tools.graph.reorder`: lower values first, elements without an `_order` last. Unlike the others, it applies only to the element that declares it, not to its subtree; the values must be comparable with each other.

Inside the macro text, `{_node}` is the node name (eg. `n12`), useful for labels and variable names, and `{_byron}` gives information on the system (`version`, `system`, `machine`, `python`, `networkx`).

**Option.** A setting of the dump, with a name starting with `$`, set with [`byron.g.set_global_option`](src/grammar/defaults/set_global_option.md). `$dump_node_info=True` adds a comment after each node with its path in the syntactic tree and its type; `$dump_header=False` drops the header line, `; Automagically written by Byron…`; `$stripped=True` dumps the bare program, with no header, no node information, and nothing after the macros (`STRIPPED_PARAMETERS`); a frame may declare it in its `extra_parameters`, to strip its subtree.

## Individuals

**Individual.** A candidate solution ([`src/byron/classes/individual.py`](files.md#byron.classes.individual)). Its **genotype** is a syntactic tree with its references, stored in the **genome**, a NetworkX `MultiDiGraph`.

**Node.** A vertex of the genome, holding one instance of a macro or frame. Nodes have unique integer IDs written as `n<number>`. **Node 0** (`NODE_ZERO`) holds [`MacroZero`](src/classes/readymade_macros/MacroZero.md) and is the root.

**Edges.** `SYNTAX` edges connect each frame to its children; together they form the **syntactic tree**, which must be an arborescence rooted at node 0. When global references create new frame instances, the structure becomes a **forest** of trees hanging from node 0. `LINK` edges connect a structural parameter to its target node.

**Path.** The path of a node is the sequence of the nodes met going down the syntactic tree (`SYNTAX` edges only) from node 0 to the node, both included. [`NodeView.path`](src/classes/node_view/NodeView.md) holds it as node views, `path_string` writes their ids without node 0 (`n1.n3.n7`), and the `_path` tag holds the element instances of those nodes. The path follows the syntactic tree, not the phenotype: a subtree moved by `force_parent` keeps its path from node 0.

**TypePath.** The TypePath of a node is the tuple of the classes of the syntactic elements along its path, eg. `(MacroZero, Program, Body, Instr)`; the `_typepath` tag of the node holds it. Since it holds classes, not nodes, the same TypePath describes nodes of different individuals of the same grammar. Global references use TypePaths to tell whether a macro lies inside the target frame.

**Absolute and partial TypePaths.** A TypePath that starts from node 0, ie. with `MacroZero`, is **absolute**; any other tuple of elements is a **partial TypePath**. A node **matches** a partial TypePath if the elements of the latter appear, consecutive and in the same order, in the TypePath of the node, before the node itself: The node lies strictly under a node of the last element, whose closest ancestors are, in order, the other elements. Thus the empty partial TypePath matches every node; `(Body,)` matches every node under a `Body`, but not the `Body` nodes; and `(Function, Body)` matches every node under a `Body` that is a child of a `Function`, but not under a `Body` nested deeper in a `Function`. A partial TypePath that starts with `MacroZero` can match only from node 0. For instance, a crossover can exchange nodes of two individuals that match the same partial TypePath. [`select_nodes(G, typepath=...)`](src/tools/selector/select_nodes.md) ([`src/byron/tools/selector.py`](files.md#byron.tools.selector)) and [`Individual.select(typepath=...)`](src/classes/individual/Individual.md) select the nodes that match a TypePath.

**Phenotype.** The text dump of the individual: the nodes of the syntactic tree written in order, each macro rendered with its parameter values and surrounded by the extra parameters. `individual.dump()` produces it, and the evaluator receives it.

## Evolution

**Genetic operator.** A function decorated with `@byron.genetic_operator(num_parents=...)` ([`src/byron/registry.py`](files.md#byron.registry)). An **initializer** (`num_parents=None`) builds random individuals from the top frame; a **mutation** (`num_parents=1`) changes one parent with a given **strength**; a **crossover** (`num_parents≥2`) combines parents. An operator that returns nothing, or raises [`ByronOperatorFailure`](src/user_messages/exception/ByronOperatorFailure.md), aborts. The built-in operators are summarized in [Genetic Operators](operators.md).

**Fitness.** The value that measures the quality of an individual, built by a function decorated with `@byron.fitness_function` ([`src/byron/fitness/`](src/fitness/)). Scalar fitnesses are maximized; [`Vector`](src/fitness/basic/Vector.md) and [`Lexicographic`](src/fitness/basic/Lexicographic.md) combine several values, and [`reverse_fitness`](src/fitness/reverse/reverse_fitness.md) ([`src/byron/fitness/reverse.py`](files.md#byron.fitness.reverse)) turns a fitness class into its minimization counterpart.

**Evaluator.** The object that computes the fitness from the phenotype: [`PythonEvaluator`](src/classes/evaluator/PythonEvaluator.md) calls a Python function; [`MakefileEvaluator`](src/classes/evaluator/MakefileEvaluator.md), [`ScriptEvaluator`](src/classes/evaluator/ScriptEvaluator.md), and [`ParallelScriptEvaluator`](src/classes/evaluator/ParallelScriptEvaluator.md) run external tools, such as a compiler and the compiled program (`examples/demos/gcc`, `examples/demos/riscv`, `examples/demos/shell-evaluators`).

**Population.** The set of individuals the EA works on ([`src/byron/classes/population.py`](files.md#byron.classes.population)). The EA, [`simple_ea`](src/ea/simple_ea/simple_ea.md), selects the parents, applies the operators, and keeps the survivors; `mu` is the population size and `lambda_` the number of operator calls per generation that create at least one offspring.

**Paranoia mode.** The heavy consistency checks Byron runs while `assert` is active, ie. unless Python is started with `-O` (`docs/paranoia.md`). These are internal consistency tests on Byron itself, not the checks of the grammar.
