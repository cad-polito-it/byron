# A Notation for Frames

The frames of a grammar can be written with Python containers and operators, instead of nested calls to `sequence` and `alternative`. The two forms give the same classes, and can be mixed freely.

| Notation | Same as |
| --- | --- |
| `'text'` | a fixed macro, [`as_macro('text')`](src/framework/macro/as_macro.md) |
| `[F1, F2, F3]` or `(F1, F2, F3)`, nested in a frame | [`sequence([F1, F2, F3])`](src/framework/framework/sequence.md) |
| `F1 - F2 - F3` | `sequence([F1, F2, F3])` |
| `{F1, F2, F3}`, nested in a frame | [`alternative([F1, F2, F3])`](src/framework/framework/alternative.md) |
| `F1 \| F2 \| F3` | `alternative([F1, F2, F3])` |

For example, these two definitions build the same frame:

```python
reg = byron.f.macro('{r}', r=byron.f.choice_parameter(['eax', 'ebx']))

body = 'push ' - reg - (reg | 'add' | 'sub') - 'pop'
body = byron.f.sequence(['push ', reg, byron.f.alternative([reg, 'add', 'sub']), 'pop'])
```

## Rules

- **Chains are flat.** `A | B | C` is one alternative of three forms, each drawn with probability 1/3, and `A - B - C` one sequence of three elements. Only the frames built by the operators are spliced: a frame built with `alternative` or `sequence`, or named (`name=` or `baptize`), stays one element.
- **`-` binds tighter than `|`.** `A - B | C` is `(A - B) | C`, as concatenation and alternation in a regular expression. Use parentheses for anything else: `A - (B | C)`.
- **Containers are cast only when nested.** The argument of `sequence`, `alternative` and `bunch` keeps its meaning: in [`byron.f.bunch(['a', 'b'])`](src/framework/framework/bunch.md) the list is the pool, while in `byron.f.bunch([['a', 'b'], 'c'])` the inner list is a sequence, one element of the pool.
- **Sets are ordered.** The elements of a set are ordered by their text or by their ids, so that an alternative is the same in every run, whatever `PYTHONHASHSEED`.
- **A macro as a top frame.** [`simple_ea`](src/ea/simple_ea/simple_ea.md) accepts a macro, or a string, as its `top_frame`, and uses it as a sequence of one macro, with a friendly hint; it also accepts a list, a tuple or a set. [`byron.f.as_frame`](src/framework/framework/as_frame.md) does the same cast.
- **Mixed bunches.** A `bunch` whose pool holds both frames and macros turns each macro into a sequence of one macro, and is a frame bunch. Mutations add, remove and swap the elements of macro bunches only, so they leave the elements of a mixed bunch alone.

## Pitfalls

- At least one operand of each `|` or `-` must be an element of the framework, and Python evaluates from the left: in `'a' | 'b' | reg`, `'a' | 'b'` comes first and fails, while `reg | 'a' | 'b'` works. Likewise, `'a' - 'b'`, `'a' | 'b'` and `['a'] - ['b']` raise `TypeError`, as Python does not know them. Write `byron.f.as_macro('a') - 'b'`, or use a list.
- `{A} | {B}` is a Python set union. It gives the same alternative as `A | B`, but by chance: `{A} - {B}` is a set difference, and does not build a sequence.
- Each operator in a chain builds a frame: `A | B | C` also builds, and never uses, the frame of `A | B`.
- In type annotations, `|` between a class of Byron and something else still builds a union type, e.g., `SElement | None`.
