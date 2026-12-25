# A Notation for Frames

The elements of a grammar can be combined with Python operators, instead of nested calls to `sequence` and `alternative`. The two forms give the same classes, and can be mixed freely.

| Notation | Same as |
| --- | --- |
| `'text'` | a fixed macro, [`as_macro('text')`](src/framework/macro/as_macro.md), or a fixed parameter, [`as_parameter('text')`](src/framework/parameter/as_parameter.md), depending on where it is |
| `A + B + C` | [`sequence([A, B, C])`](src/framework/framework/sequence.md) |
| `A \| B \| C` | [`alternative([A, B, C])`](src/framework/framework/alternative.md) |
| `[A \| B]` | a nested group: `A \| B` as a single element |
| `(A \| B)` | `A \| B`: parentheses only set the priority, as anywhere in Python |

For example, these two definitions build the same frame:

```python
reg = byron.f.macro('{r}', r=byron.f.choice_parameter(['eax', 'ebx']))

body = 'push ' + reg + (reg | 'add' | 'sub') + 'pop'
body = byron.f.sequence(['push ', reg, byron.f.alternative([reg, 'add', 'sub']), 'pop'])
```

## Alternatives

An alternative takes one of its forms, all equally probable. It is of the same kind as its forms, and can be used wherever they can:

| Forms | Result | Where it goes |
| --- | --- | --- |
| only macros | a [`MacroAlternative`](src/classes/macro/MacroAlternative.md), a macro | in a sequence, in the pool of a bunch, as the target of a reference |
| only frames, or frames and macros | a [`FrameAlternative`](src/classes/frame/FrameAlternative.md), a frame | in a sequence, in the pool of a bunch, as a top frame |
| only parameters | a [`ParameterAlternative`](src/classes/parameter/ParameterAlternative.md), a parameter | in a macro |

An alternative of parameters lets a macro take operands of different kinds:

```python
register = byron.f.choice_parameter(['ax', 'bx', 'cx'])
number = byron.f.integer_parameter(0, 256)
mov = byron.f.macro('mov {dst}, {src}', dst=register, src=register | number)
```

- Parameters cannot be mixed with macros or frames: to do so, write the parameter in a macro, `byron.f.macro('{p}', p=number)`.
- A form of an alternative of parameters may be a local or a global reference, as in `byron.f.macro('jmp {t}', t=byron.f.local_reference() | byron.f.global_reference(proc) | 'end')`; it cannot be a frame parameter nor a shared parameter. A choice between those is an alternative of macros, each with its parameter. A whole alternative can be shared, `byron.f.make_shared_parameter(register | number)`, unless one of its forms is a reference.
- An alternative of parameters has no `name`, `max_instances`, or extra parameters: they belong to the macro, or to the frame, that contains it.
- A string takes the kind of the elements around it: it is a fixed parameter in `number | 'cx'` and in `byron.f.macro('mov {dst}', dst='cx')`, and a fixed macro anywhere else. Therefore `byron.f.alternative(['ax', 'bx'])` is an alternative of two macros; a friendly hint suggests `choice_parameter`, in case a parameter was meant.
- During the evolution, each kind has its own mutation, which gives another form to an alternative (see [the operators](operators.md#alternative-mutations)).

**Alternative or bunch?** `A | B` and `byron.f.bunch([A, B])` both write either `A` or `B`. The alternative of macros is a single macro: the reference to it survives a change of form, and it can be an element of a larger bunch. The bunch is a frame that contains a macro, and it is the choice when the number of elements varies, as in `byron.f.bunch([A, B], size=(1, 10))`.

## Nesting

A chain of the same operator is flat, with or without parentheses. Square brackets around **one** element make a nested group, which counts as a single element:

| Notation | Probabilities of `A`, `B`, and `C` |
| --- | --- |
| `A \| B \| C`, `A \| (B \| C)`, `(A \| B) \| C` | 1/3, 1/3, 1/3 |
| `A \| [B \| C]` | 1/2, 1/4, 1/4 |
| `[A \| B] \| C` | 1/4, 1/4, 1/2 |

- With different operators, the brackets are not needed: `A + (B | C)` and `A + [B | C]` are the same sequence.
- A variable makes no difference: with `x = A | B`, `x | C` is flat, and `[x] | C` is nested.
- Only the elements built by the operators are spliced: one built with `alternative` or `sequence`, or that has a name (`name=` or `baptize`), stays a single element.
- Two groups cannot be the only operands, since both are plain lists for Python: `[A | B] | [C | D]` raises `TypeError`, and `[A + B] + [C + D]` joins the two lists. Write `byron.f.alternative([A | B, C | D])` and `byron.f.sequence([A + B, C + D])`.

## Rules

- **`+` binds tighter than `|`.** `A + B | C` is `(A + B) | C`, as concatenation and alternation in a regular expression. Use parentheses for anything else: `A + (B | C)`.
- **No other container inside a frame.** The argument of `sequence`, `alternative`, and `bunch` is a plain collection of elements, e.g., the pool of [`byron.f.bunch(['a', 'b'])`](src/framework/framework/bunch.md), and that of `bnf` a list of lists. Inside it, a list of more than one element, a tuple, or a set is an error: write `A + B` or `A | B`.
- **Sets are ordered.** The elements of a set, as the argument of `alternative` or `bunch`, are ordered by their text or by their ids, so that the grammar is the same in every run, whatever `PYTHONHASHSEED`.
- **A macro as a top frame.** [`simple_ea`](src/ea/simple_ea/simple_ea.md) accepts a macro, or a string, as its `top_frame`, and uses it as a sequence of one macro, with a friendly hint. [`byron.f.as_frame`](src/framework/framework/as_frame.md) does the same cast.
- **Mixed bunches.** A `bunch` whose pool holds both frames and macros turns each macro into a sequence of one macro, and is a frame bunch. Mutations add, remove, and swap the elements of macro bunches only, so they leave the elements of a mixed bunch alone. An alternative of macros is a macro: a pool of macros and alternatives of macros makes a macro bunch.

## Pitfalls

- At least one operand of each operator must be an element of the framework, and Python evaluates from the left: in `'a' | 'b' | reg`, `'a' | 'b'` comes first and fails, while `reg | 'a' | 'b'` works.
- **`'a' + 'b' + reg` gives no error, but it is a sequence of two elements, not three**: Python joins the strings first, and the first macro is `'ab'`. Write `byron.f.as_macro('a') + 'b' + reg`, or use `sequence`.
- Each operator in a chain builds an element: `A | B | C` also builds, and never uses, `A | B`.
- In type annotations, `|` between a base class of Byron and something else still builds a union type, e.g., `SElement | None`.
- Until December 2026, `A - B` was a sequence, a nested list or tuple a sequence, and a nested set an alternative. They are now errors.
