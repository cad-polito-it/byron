###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################

# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.

# =[ HISTORY ]===============================================================
# v1 / August 2023 / Squillero (GX)

r"""# Byron: Instructions for AI Agents

Audience: LLM assistants (Claude, Gemini in Colab, Copilot, ...) helping a user
write a Byron experiment. Checked against Byron 0.8a2.dev10. Byron is alpha
software: if this docstring and the installed package disagree, trust the
package (`help(byron.g.bunch)`, `byron.__version__`). Do not invent API: every
name you need is here or in the other docstrings. Read it with
`print(byron.__doc__)` (it is `None` under `python -OO`).

## 1. What Byron is

- Evolutionary source-code fuzzer (successor of MicroGP). It generates random
  programs in ANY textual language from a user-declared grammar, then improves
  them with an evolutionary algorithm (EA) driven by a fitness.
- The user supplies three things: **grammar** (which programs are legal) +
  **evaluator** (program text -> fitness) + **EA call**.
- Pipeline: grammar classes -> individual (typed directed multigraph: a
  syntactic tree plus reference edges) -> phenotype (`str`, the program) ->
  evaluator -> fitness (larger is better) -> selection, mutation, crossover.
- Good for: assembly/C/Go/... test programs, compiler and simulator fuzzing,
  performance or power stress programs, symbolic regression, bit strings, any
  structured text. Bad for: plain numeric optimization (use a dedicated
  optimizer).

## 2. Your workflow

1. Ask what you cannot infer: target language and one example of a valid
   program; what varies and what is fixed boilerplate; how a program is run, on
   which machine, with which tools; what number says that a program is better;
   time per evaluation and total budget.
2. Write the grammar bottom-up: parameters -> macros -> bunches/sequences -> top
   frame.
3. Print several samples with different seeds (section 7) and check them with
   the real compiler/interpreter BEFORE any evolution. Fix the grammar until
   (nearly) every sample is valid.
4. Write the evaluator; test it on one sample and on a deliberately broken
   program.
5. Run a tiny EA (`max_generation` 3-5), then scale up.
6. Show the best program; save it.

## 3. Setup

- Python >= 3.13. CHECK FIRST (`python --version`): on an older Python, `pip`
  may silently pick an old release with a different API (`byron.f`, no
  `byron.g`), or fail. If the notebook kernel is older, use a local 3.13+
  environment.
- `pip install -U "byron[all]"` (in a notebook: `%pip install -U "byron[all]"`,
  then restart the kernel if Byron was already imported). Extras: matplotlib,
  joblib, psutil, scipy. SymPy is separate, needed only for `strip='sympy'`.
- Import: `import byron` (guesses a profile), or
  `from byron.notebook import byron`, `from byron.debug import byron`
  (developing a script), `from byron.production import byron` (real runs with
  `python -O`).
- `python -O script.py` removes the costly paranoia checks: much faster. Develop
  WITHOUT `-O` (the checks catch grammar mistakes), run long experiments WITH
  it.
- Aliases: `byron.g` grammar, `byron.ea`, `byron.evaluator`, `byron.fitness` (or
  `byron.fit`), `byron.rrandom` random generator, `byron.logging`.

Minimal complete program (OneMax):

```python
import byron

@byron.fitness_function
def fitness(phenotype: str) -> int:
    return phenotype.count('1')

macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', 50))
top_frame = byron.g.sequence([macro])
evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)
population = byron.ea.simple_ea(
    top_frame, evaluator, max_fitness=50, parameters={'max_generation': 20}, checkpoint_file=None
)
print(population[0].fitness, population[0].phenotype)
```

In the snippets below, `g = byron.g`.

## 4. Grammar

Factories return CLASSES, not objects; Byron instantiates them. Never call
`mutate()` or instantiate elements yourself.

### 4.1 Parameters (values inside a macro)

ALL RANGES ARE HALF-OPEN: `integer_parameter(0, 256)` is 0..255.

| Factory | Value |
|---|---|
| `g.integer_parameter(min, max)` | integer |
| `g.float_parameter(min, max, sigma=0.8, initial_value=None)` | float |
| `g.ieee_float_parameter(bits, initial_value=(-1, 1))` | finite float of 16, 32 or 64 bits |
| `g.choice_parameter([...])` | one of the values: opcode, register, operator; all of the same type, no duplicates |
| `g.array_parameter(symbols, length, sep=None)` | fixed-length string of symbols |
| `g.float_array_parameter(min, max, length, sep=' ')` | fixed-length list of floats, as text |
| `g.counter_parameter()` | 1, 2, 3, ... from the top of the text |
| `g.make_shared_parameter(param)` | one value shared by all its occurrences in an individual; create ONCE and reuse the variable; not for references |
| `P1 \| P2 \| 'text'` | operand of alternative kinds, e.g. `register \| immediate`; at least one real parameter first |
| `g.local_reference(...)`, `g.global_reference(...)`, `g.frame_parameter(...)` | structural, see 4.4-4.6 |

### 4.2 Macros (text)

`g.macro(text, **params)`: a fragment of text, usually an instruction or a line.
It ends with a newline by default.

- `str.format` syntax: `{x}`, `{x:#x}`, `{x:04d}`, `{x:.3f}`. The same
  placeholder used twice writes the same value.
- LITERAL BRACES in `g.macro` text must be doubled:
  `g.macro('func {_node}() {{', _label='')`. A plain string used as an element
  (`'int main() {'` in a sequence) takes single braces.
  `g.macro(..., safe_format=True)` leaves unknown braces alone (JSON), but does
  not fill `{_node.attribute}`.
- `{_node}` is the unique name of the node (`n12`): use it to build names of
  variables, functions, labels. `{_node.id}` is the bare number.
- Do not hide variability in text: whatever should evolve must be a parameter or
  an element.
- `g.macro` has no `name=` (it would be a parameter); name it with
  `m.baptize('name')`, which returns `None`.

### 4.3 Frames (structure)

| Factory | Shorthand | Meaning |
|---|---|---|
| `g.sequence([a, b, c])` | `a + b + c` | all, in order |
| `g.alternative([a, b])` | `a \| b` | exactly one, equally likely; same kind (parameter, macro, frame) as its forms |
| `g.bunch([m1, m2], size=(min, max), weights=[..])` | | variable number of elements drawn from the pool: THE body of a program |
| `g.bnf([[x], [g.SELF, op, g.SELF]])` | | recursive rule; outer list = alternatives, inner lists = sequences; written on one line |

- Strings are cast to fixed macros, or to fixed parameters among parameters.
- `size=n` exactly n; `size=(min, max)` means min..max-1;
  `size=(min, max, initial)` starts with `initial` and may grow.
- `weights`: integers, one per element of the pool.
- `separator=', '` in a bunch: written between elements; usually with
  `_text_after_macro=''`.
- Shorthands need a Byron element on one side of each operator:
  `'a' + 'b' + reg` silently gives the single macro `'ab'`. When in doubt, use
  the factories.
- A pool of macros only gives a macro bunch, which has the richest set of
  genetic operators (add, remove, swap, crossover). Prefer it for the main body.
  A pool that contains even one frame turns the whole bunch into a frame bunch,
  with fewer operators. To put a compound statement in a macro bunch, make it a
  macro with frame parameters (4.6).
- Only `bnf` (via `g.SELF`) and references/frame parameters by name can be
  recursive. `bnf(..., depth_limit=20, strip=True)`: `strip=''` joins tokens
  with nothing, `None` one token per line, `'sympy'` simplifies.
- Options of `sequence`, `alternative`, `bunch`: `name='x'` (unique),
  `max_instances=n`, extra parameters.

Extra parameters are keywords starting with `_`, inherited by everything below
the element, closest wins: `_label` (default `'{_node}:\n'`),
`_text_before_macro`, `_text_after_macro` (default `'\n'`),
`_text_before_frame`, `_text_after_frame`, `_text_before_node`,
`_text_after_node`, `_comment` (default `';'`). Indentation:
`g.bunch(pool, size=.., _text_before_macro='    ')`; it is not cumulative (a
nested block needs its own, deeper value) and applies to the first line of each
macro only.

ALWAYS set the comment token of the language: Byron writes a header comment as
the first line of every program.

```python
g.set_global_parameter('_comment', '#')  # '//' for C and Go; before creating any population
# g.set_global_option('$dump_header', False)  # or drop the header altogether
```

### 4.4 Labels and jumps: `local_reference`

`g.local_reference(backward=True, loop=True, forward=True)` points to a SIBLING,
i.e. another child of the same frame (for a macro in a bunch, another
instruction of the same bunch). `loop` = the macro itself. The placeholder
writes the name of the target; the target automatically gets `_label` before it.

```python
reg = g.choice_parameter(['eax', 'ebx', 'ecx', 'edx'])
imm = g.integer_parameter(0, 2**8)
alu = g.macro('{op} {dst}, {src}', op=g.choice_parameter(['add', 'sub', 'and', 'xor']), dst=reg, src=reg | imm)
branch = g.macro(
    '{jcc} {target}',
    jcc=g.choice_parameter(['jz', 'jnz', 'jc', 'jnc']),
    target=g.local_reference(backward=False, loop=False, forward=True) | 'done',
)
body = g.bunch([alu, branch], size=(10, 50), weights=[5, 1])
program = g.sequence(['main:', body, 'done:', 'ret'], _label='{_node}:\n')
```

- Backward or self jumps can loop forever: allow them only with a `timeout` in
  the evaluator, or with a bounded loop (4.6). Forward-only jumps always
  terminate.
- A reference with NO legal target makes the individual fail. A forward-only
  jump cannot be the last sibling, hence `| 'done'` above: a fixed label as a
  fallback.
- Label syntax is a grammar matter: `_label='.L{_node}:\n'` needs
  `'jmp .L{target}'`.
- Line-numbered languages (BASIC): `_label=''`, write `'{_node.id:d}0 ...'` and
  `'GOTO {ref:d}0'`.

### 4.5 Functions and variables: `global_reference`

`g.global_reference(target, creative_zeal=1, first_macro=None, scope=None)`
points to a macro anywhere in the individual. `target` is a frame or macro
class, or the name of a frame (which may be defined later, so recursion is
possible).

- `creative_zeal`: how eagerly a NEW target is created. Integer n = n extra
  slots besides the existing targets; float p = probability. `0` = only existing
  ones.
- Target is a FRAME (a function): it points to the first macro of an instance
  (`first_macro=False`: to any macro inside). New instances are written after
  the main program. Functions no longer called are removed automatically.
- Target is a MACRO (a declaration): new ones are added to a bunch whose pool
  contains that macro. THAT BUNCH MUST EXIST in the program, with room:
  `g.bunch([variable], size=(0, 20, 0))`. Without it, no individual can be
  generated.
- `scope`: restricts targets to an enclosing frame. Integer = level counted from
  the nearest enclosing frame (0; bunches count), or the name of a frame. Use it
  for local variables.
- The declaring macro writes its own name with `{_node}` and must set
  `_label=''`, or a spurious label is printed.

Subroutines, in assembly:

```python
nop = g.macro('nop')
sub = g.sequence([g.macro('\nsub_{_node}:', _label=''), g.bunch([alu, nop], size=(1, 6)), 'ret'])
call = g.macro('call sub_{f}', f=g.global_reference(sub, creative_zeal=1, first_macro=True))
program = g.sequence(['main:', g.bunch([alu, call], size=(5, 20), weights=[4, 1]), 'ret'])
```

Languages that need the definition before its use (C, scripts): put a
placeholder frame where the functions must go, and call `force_parent`:

```python
hole = g.sequence(['// functions'])
func = g.sequence([g.macro('int {_node}(void) {{', _label=''), 'return 1;', '}'])
func.force_parent(hole)
invoke = g.macro('x += {f}();', f=g.global_reference(func, first_macro=True))
program = g.sequence([hole, 'int main(void) {', 'int x = 0;', g.bunch([invoke], size=(1, 5)), 'return x;', '}'])
```

Variables, from the simplest:

1. Fixed names, declared in fixed text:
   `var = g.choice_parameter(['a', 'b', 'c'])`. PREFER THIS unless the number of
   variables must evolve. The same goes for registers.
2. Global variables created on demand:

```python
num = g.integer_parameter(0, 256)
variable = g.macro('var {_node} uint64 = {v}', v=num, _label='')
assign = g.macro('{x} {op}= {n}', x=g.global_reference(variable), op=g.choice_parameter(['+', '-', '*', '^']), n=num)
program = g.sequence(
    [
        'package main',
        g.bunch([variable], size=(0, 20, 0)),  # the home of the new variables
        'func evolved() uint64 {',
        g.bunch([assign], size=(2, 20)),
        g.macro('return {x}\n}}', x=g.global_reference(variable)),
    ]
)
```

3. Local variables: put `g.bunch([variable], size=(0, 10, 0))` inside the
   function frame, and restrict every reference: `scope=0` for a macro that is a
   direct child of the function, `scope=1` for a macro in a bunch that is a
   child of the function. `scope='name'` with `g.sequence([...], name='name')`
   does not depend on the depth.

Unused variables may be left behind by mutations: where that is an error (Go
locals), write the use in the declaration, e.g.
`'var {_node} uint64 = {v}; _ = {_node}'`.

### 4.6 Conditions, expressions, nested blocks: `frame_parameter`

`g.frame_parameter(frame, strip=True)` writes a whole frame inside a macro, in
place of the placeholder. `strip=True` puts it on one line (expressions,
conditions); `strip=None` keeps the lines (blocks). The result is still a macro,
so it can go in a macro bunch.

```python
var = g.choice_parameter(['a', 'b', 'c'])
num = g.integer_parameter(1, 100)
expr = g.bnf(
    [[var | num], ['(', g.SELF, g.choice_parameter(['+', '-', '*']), g.SELF, ')']], depth_limit=6
)
assign = g.macro('{v} = {e};', v=var, e=g.frame_parameter(expr))
cond = g.macro('{x} {op} {y}', x=var, op=g.choice_parameter(['<', '>', '==', '!=']), y=var | num) | 'a > 0'
block = g.bunch([assign], size=(1, 4), _text_before_macro='    ')
if_ = g.macro('if ({c}) {{\n{b}}}', c=g.frame_parameter(cond), b=g.frame_parameter(block, strip=None))
loop = g.macro('for (int i{_node} = 0; i{_node} < {n}; ++i{_node}) {{\n{b}}}', n=num, b=g.frame_parameter(block, strip=None))
body = g.bunch([assign, if_, loop], size=(3, 15), weights=[4, 1, 1])
```

- The target of `frame_parameter` is a frame, an alternative of macros, or the
  name of one; not a single plain macro (wrap it: `g.sequence([m])`).
- Loops: always bounded by a counter.
- Local references inside a block reach only that block.

### 4.7 Checks

Rules that the structure cannot express. The function gets a view of the node
(`.children`, `.parent`, `.p.<parameter>`) and returns a bool; invalid
individuals are discarded.

```python
item = g.macro('{x}', x=g.integer_parameter(0, 100))
distinct = g.bunch([item], size=5)
distinct.add_node_check(lambda node: len({c.p.x for c in node.children}) == len(node.children))
```

Use checks only for conditions that a random program satisfies OFTEN. Otherwise,
make the rule structural.

## 5. What makes a grammar effective

- **Valid by construction.** Every invalid program wastes an evaluation. Exclude
  division by zero (constants from 1, or a guarded `div()` helper), undeclared
  names, type errors, unbounded loops, out-of-range immediates. A few percent of
  failures is fine.
- **Small steps, small effects.** One instruction = one macro. Do not put a
  whole program in one macro, nor an opcode with its operands in one
  `choice_parameter`: use separate parameters.
- **One macro per operand format**, not per opcode: `'{op} {r1}, {r2}'` with a
  choice of opcodes. Weight it by the number of opcodes to keep opcodes equally
  likely (`weights=[ops.NUM_ALTERNATIVES, ...]`).
- **Variable-length bunch for the body**, with a generous range:
  `size=(5, 100)`. Fixed sizes disable adding and removing instructions.
- **Boilerplate is fixed text**: prologue, epilogue, declarations, saving
  registers, initialization. Initialize every register/variable that is read,
  for deterministic results.
- **Expose the result**: the last fixed lines return or print what the fitness
  needs.
- **Restrict first, extend later**: few registers and opcodes, then more once
  the loop works.
- Ordered integers mutate by small steps: use `integer_parameter` for
  quantities, `choice_parameter` for categories.
- **Safety**: evolved programs are random programs that really run. Never
  include instructions or calls that delete files, open the network, spawn
  processes or allocate without bound; run untrusted ones in a container or VM.

## 6. Evaluator and fitness

### 6.1 Fitness rules

- LARGER IS BETTER. To minimize: return the negated value, or use
  `@byron.fitness_function(type_=byron.fitness.reverse_fitness(byron.fitness.Scalar))`.
- Return type: `int` -> `Integer`, `float` -> `Scalar` (approximate equality),
  list/tuple -> `Lexicographic` (the first item matters most, the next ones
  break ties). ALWAYS THE SAME TYPE AND LENGTH: returning `0` in one branch and
  `0.5` in another stops the run; write `0.0`.
- Give a gradient: "7 tests of 10 passed" or an error measure, not pass/fail. If
  most random programs get the same value, evolution is blind: reward partial
  progress.
- Control bloat with a second component: `return [score, -len(program)]`.
- An individual is evaluated once: for noisy measures (time, power) return the
  median of several runs.
- Failed programs (compile error, crash, timeout) need a fitness worse than any
  real one.

### 6.2 Which evaluator

| Situation | Use |
|---|---|
| Python code can score the text; notebooks/Colab | `PythonEvaluator(fn)` |
| Fast Python function | `backend=None` (default) |
| `fn` waits for a subprocess, file or network | `backend='thread_pool'` |
| CPU-heavy pure Python | `backend='joblib'` |
| A command evaluates ONE file | `ParallelScriptEvaluator(script, filename, ...)` |
| Several build steps | `MakefileEvaluator(filename, required_files=[...], ...)` |
| One script evaluates ALL the files of a generation | `PopulationScriptEvaluator(script, filename_format='ind{i:06}.s')` |

Options of all of them: `strip_phenotypes=True` (drops the header, indentation
and empty lines; NOT for whitespace-sensitive languages), `max_workers=n`,
`problems=True`. `default_result`: the fitness of a failed evaluation; without
it, the first failure STOPS the run. It is a value for `PythonEvaluator` (same
type as the fitness: `-1.0`), a string for the others (`'-1'`).

### 6.3 `PythonEvaluator` with an external tool (works in Colab)

```python
import subprocess, tempfile
from pathlib import Path

@byron.fitness_function
def run_c(program: str) -> float:
    with tempfile.TemporaryDirectory() as tmp:
        src, exe = Path(tmp, 'prog.c'), Path(tmp, 'prog')
        src.write_text(program, encoding='utf-8')
        subprocess.run(['gcc', '-O1', '-w', src, '-o', exe], check=True, capture_output=True, timeout=30)
        result = subprocess.run([exe], check=True, capture_output=True, text=True, timeout=2)
    return float(result.stdout)

evaluator = byron.evaluator.PythonEvaluator(run_c, backend='thread_pool', default_result=-1.0)
```

`check=True` and `timeout=` raise on failures, which `default_result` turns into
a fitness. Byron cannot interrupt a Python function: put a `timeout` on every
subprocess, and never `exec()` evolved code with possible endless loops in the
main process.

### 6.4 External evaluators: the contract

- The command must exit with status 0 and print ONLY the fitness on standard
  output: one number, or several separated by spaces (lexicographic). Always
  larger-is-better: print the negated value to minimize. Diagnostics go to
  standard error.
- `timeout=60` seconds by default.
-
  `ParallelScriptEvaluator('/abs/path/run.sh', 'prog.s', other_required_files=('main.c',), flags=(), default_result='-1')`
  runs `run.sh [flags] prog.s main.c` in a fresh temporary directory for each
  individual. The script is NOT copied there: give a command in the PATH
  (`'go'`) or an ABSOLUTE path (`str(Path('run.sh').resolve())`); `'./run.sh'`
  fails. The script must be executable (`chmod +x`).
- `MakefileEvaluator('prog.s', required_files=['main.c'], default_result='-1')`
  symlinks `Makefile` and the required files into a temporary directory, writes
  `prog.s`, runs `make -s`. The first rule must build, run, and print the
  fitness.
- `PopulationScriptEvaluator('./run_all.sh')` writes all the files in the
  current directory and calls the script once with all the names. It must print
  ONE LINE PER FILE, in order, even for the failed ones.
- Relative required files are resolved from the working directory at the
  creation of the evaluator: create it in the right folder.
- macOS has no `timeout` command (`gtimeout`, from coreutils): prefer the
  `timeout` option of the evaluator.

```sh
#!/bin/sh
# run.sh: $1 is the evolved assembly, $2 is main.c
gcc -o prog "$1" "$2" || exit 1
./prog
```

### 6.5 Fuzzing: keep the failures

`problems=True` saves the individuals that crash, time out or fail in
`problems.json.gz`. For more control:

```python
log = byron.evaluator.ProblemLog(
    'problems.json.gz',
    slowest=20,  # also keep the 20 slowest
    check=lambda phenotype, fitness, result: 'mismatch' if float(fitness) < 0 else None,  # your own kind of problem
)
```

Inspect with `byron problems --list`, `byron problems --export 42` (needs
`byron[cli]`).

## 7. Testing the grammar

```python
sample = g.sequence([g.bunch(['nop', 'hlt'], size=(2, 6))])
for seed in range(3):
    print(byron.as_text(sample, seed=seed))
```

- In a notebook `as_text` prints and returns `None`; in a script it returns the
  string. It omits the header, and its default is `seed=42`: the same sample
  each time.
- It works on any element, parameters included: test small pieces first.
  `node_info=True` shows which element wrote each line.
- `as_text`, `as_forest` and `as_lgp` NEVER RETURN IF THE GRAMMAR CANNOT BE
  SATISFIED (known bug M25). For the first test of a new grammar use
  `byron.op.generate_individual(top_frame=top)`, which gives up with a
  `ByronError` that tells the reason, as `simple_ea` does. Usual causes: a
  reference has no possible target, a macro target has no bunch, `max_instances`
  or a check is too strict, or a recursion is too deep.
- `byron.as_forest(x)` and `byron.as_lgp(x)` draw the structure (matplotlib); in
  scripts they write `byron_forest.svg` and `byron_lgp.svg` in the current
  directory.
- To get the text exactly as evaluators see it:
  `ind = byron.op.generate_individual(top_frame=top)`, then `ind.phenotype`
  (`top` must be a frame). Call the decorated fitness function on it:
  `run_c(ind.phenotype)`.

## 8. Running the EA

```python
@byron.fitness_function
def shortest(program: str) -> int:
    return -len(program)

byron.rrandom.seed(42)
population = byron.ea.simple_ea(
    sample,
    byron.evaluator.PythonEvaluator(shortest, strip_phenotypes=True),
    max_fitness=-7,  # stop here; omit if the optimum is unknown
    parameters={'mu': 30, 'lambda': 20, 'max_generation': 10},
    checkpoint_file=None,
)
best = population[0]  # sorted, best first
print(best.fitness, best.phenotype)
```

- `parameters`: `mu` population size (10), `lambda` operator calls per
  generation (20), `max_generation` (100), `strength` (0.5, self-adapting),
  `tournament_size` (2). The defaults are small: for real problems start from
  `mu` 30-100 and `lambda` 20-100. Evaluations are roughly
  `mu + lambda * max_generation`, or more, as an operator may give two
  offspring: check them against the time budget.
- Operators are chosen and adapted automatically: do not tune or list them.
- `lifespan=n` removes the individuals older than n generations (more
  diversity); `num_heroes=k` spares the best k. `stopper=f`: a callable,
  `population -> bool`.
- `max_fitness` is a plain value of the kind the function returns.
- Checkpoints: by default each generation is saved in
  `checkpoint_{generation}.json` in the current directory, and a NEW run DELETES
  the existing files of that name. Resume with `resume=True` and the same
  grammar code; raise `max_generation`. `checkpoint_file=None` for toys,
  `'myrun_{generation}.json'` for a private name.
- Reports: `byron.status.operators_stats()`, `evaluator.fitness_stats()`,
  `evaluator.time_stats()` (these two only for `PythonEvaluator` and
  `ParallelScriptEvaluator`).
- Log level: `byron.logging.set_level(byron.logging.WARNING)` (or `INFO`,
  `DEBUG`).
- Randomness in your own code (fitness samples, grammar): only `byron.rrandom`,
  never `random` or `numpy.random`, or runs are not reproducible. Use
  `strip_phenotypes=True` or ignore the header if the fitness depends on the raw
  text: the header contains the date.

## 9. Complete example: evolving C

Uses `run_c` from 6.3. Goal: a function that returns a number with as many 1
bits as possible.

```python
g.set_global_parameter('_comment', '//')
var = g.choice_parameter(['a', 'b', 'c'])
num = g.integer_parameter(1, 256)
ops = g.choice_parameter(['+', '-', '*', '^', '|', '&'])
shift = g.macro('{x} = {y} {op} {n};', x=var, y=var, op=g.choice_parameter(['<<', '>>']), n=g.integer_parameter(1, 64))
arith = g.macro('{x} = {y} {op} {z};', x=var, y=var, op=ops, z=var | num)
block = g.bunch([arith, shift], size=(1, 4), _text_before_macro='    ')
cond = g.sequence([g.macro('{x} {op} {y}', x=var, op=g.choice_parameter(['<', '>', '==']), y=var | num)])
if_ = g.macro('if ({c}) {{\n{b}}}', c=g.frame_parameter(cond), b=g.frame_parameter(block, strip=None))
top_frame = g.sequence(
    [
        '#include <stdio.h>',
        'static unsigned long long evolved(void) {',
        g.macro('unsigned long long a = {i}, b = {j}, c = {k};', i=num, j=num, k=num),
        g.bunch([arith, shift, if_], size=(3, 30), weights=[4, 2, 1]),
        'return a;',
        '}',
        'int main(void) { printf("%d\\n", __builtin_popcountll(evolved())); }',
    ]
)
print(byron.as_text(top_frame))
evaluator = byron.evaluator.PythonEvaluator(run_c, backend='thread_pool', default_result=-1.0)
population = byron.ea.simple_ea(
    top_frame, evaluator, max_fitness=64, parameters={'mu': 10, 'lambda': 10, 'max_generation': 3}, checkpoint_file=None
)
print(population[0].fitness, population[0].phenotype)
```

## 10. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `frame 'x' is already defined` | Names (`name=`) are unique per process: re-running a notebook cell fails. Drop `name=` where it is not needed, or restart the kernel |
| `as_text` hangs, "abort rate" warnings, or `no valid individual` | Unsatisfiable grammar: section 7 |
| `KeyError`/`ValueError` from the text of a macro | Undoubled literal brace, or a placeholder without its parameter |
| Stray `n12:` lines | The target of a reference prints its label: `_label=''` in the macro that writes its own name, or set `_label` to the syntax of the language |
| Syntax error on line 1 of every program | Header comment: set `_comment`, or `$dump_header` to `False` |
| `Different Fitness types` | The function mixes `int` and `float`, or list lengths |
| `failed to evaluate ...: expected exit status 0` | The tool failed: read the standard error in the log, fix it, then set `default_result` |
| `No such file or directory: './run.sh'` | `ParallelScriptEvaluator` needs an absolute path |
| Every fitness is the `default_result` | The toolchain or the grammar is broken, not the evolution: evaluate one sample by hand |
| Fitness does not improve | No gradient in the fitness; too few evaluations; body too short; macros too coarse |
| "Paranoia checks are enabled" | Harmless while developing; use `python -O` for real runs |
| `ByronFriendlyWarning` | Read it: it usually points to a real mistake, e.g. a range off by one |
| `module 'byron' has no attribute 'g'` | Old release: Python >= 3.13 and `pip install -U byron` |

Old tutorials and older LLM training data use `byron.f`/`byron.framework` (now
`byron.g`/`byron.grammar`), `vanilla_ea`/`adaptive_ea` (now `simple_ea`),
`max_generation=` as an argument (now in `parameters`), `ScriptEvaluator` (now
`PopulationScriptEvaluator`), `A - B` or nested tuples and sets in frames (now
`A + B`, `A | B`). Do not use the old forms.

## 11. More

Site: <https://cad-polito-it.github.io/byron/>. Pages: `notation` (shorthands),
`references` (labels, scopes, order of the text), `terminology`, `problems`,
`checkpointing`, `profiles`. Runnable demos:
<https://github.com/cad-polito-it/byron/tree/alpha/examples/demos> (`classics`
toy problems, `gcc` x86-64 and ARM64, `riscv`, `mips`, `golang` with variables,
functions, `if`, loops).
"""  # noqa: W505

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

from typing import TextIO

from byron import classes, ea, grammar, logging, operators, profiles, status, user_messages  # noqa: F401
from byron import classes as C  # noqa: F401
from byron import evaluator_ as evaluator  # noqa: F401
from byron import fitness_ as fit  # noqa: F401
from byron import fitness_ as fitness  # noqa: F401
from byron import grammar as g  # noqa: F401
from byron import operators as op  # noqa: F401
from byron.classes.node import NODE_ZERO  # noqa: F401
from byron.ea import checkpoint  # noqa: F401
from byron.fitness_log import FitnessLog as FitnessLog  # noqa: F403
from byron.global_symbols import ATTRIBUTE_PROVIDERS as ATTRIBUTE_PROVIDERS  # noqa: F403
from byron.global_symbols import ATTRIBUTE_SELEMENT as ATTRIBUTE_SELEMENT
from byron.global_symbols import ATTRIBUTE_SHARED as ATTRIBUTE_SHARED
from byron.global_symbols import ATTRIBUTE_SIGNATURE as ATTRIBUTE_SIGNATURE
from byron.global_symbols import BYRON_TAG as BYRON_TAG
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS as DEFAULT_EXTRA_PARAMETERS
from byron.global_symbols import DEFAULT_OPTIONS as DEFAULT_OPTIONS
from byron.global_symbols import FITNESS_FUNCTION as FITNESS_FUNCTION
from byron.global_symbols import FRAME as FRAME
from byron.global_symbols import GENETIC_OPERATOR as GENETIC_OPERATOR
from byron.global_symbols import LINK as LINK
from byron.global_symbols import LOG_LAPSES as LOG_LAPSES
from byron.global_symbols import LOGGING_DEBUG as LOGGING_DEBUG
from byron.global_symbols import LOGGING_ERROR as LOGGING_ERROR
from byron.global_symbols import LOGGING_INFO as LOGGING_INFO
from byron.global_symbols import LOGGING_WARNING as LOGGING_WARNING
from byron.global_symbols import MACRO as MACRO
from byron.global_symbols import PARANOIA_SYSTEM_ERROR as PARANOIA_SYSTEM_ERROR
from byron.global_symbols import PARANOIA_TYPE_ERROR as PARANOIA_TYPE_ERROR
from byron.global_symbols import PARANOIA_VALUE_ERROR as PARANOIA_VALUE_ERROR
from byron.global_symbols import SE_DIRECTORY as SE_DIRECTORY
from byron.global_symbols import STRIPPED_PARAMETERS as STRIPPED_PARAMETERS
from byron.global_symbols import SYNTAX as SYNTAX
from byron.global_symbols import __author__ as __author__
from byron.global_symbols import __codename__ as __codename__
from byron.global_symbols import __copyright__ as __copyright__
from byron.global_symbols import __date__ as __date__
from byron.global_symbols import __version__ as __version__
from byron.global_symbols import debug_mode as debug_mode
from byron.global_symbols import joblib_available as joblib_available
from byron.global_symbols import main_process as main_process
from byron.global_symbols import matplotlib_available as matplotlib_available
from byron.global_symbols import notebook_mode as notebook_mode
from byron.global_symbols import paranoia_mode as paranoia_mode
from byron.global_symbols import psutil_available as psutil_available
from byron.global_symbols import scipy_available as scipy_available
from byron.global_symbols import test_mode as test_mode
from byron.logging import setup_logger  # noqa: F401
from byron.profiles import current_profile  # noqa: F401
from byron.randy import rrandom  # noqa: F401
from byron.registry import Statistics as Statistics  # noqa: F403
from byron.registry import fitness_function as fitness_function
from byron.registry import genetic_operator as genetic_operator
from byron.registry import get_byron_type as get_byron_type
from byron.show_element import as_forest as as_forest
from byron.show_element import as_lgp as as_lgp
from byron.show_element import as_text as as_text
from byron.show_element import estimate_size as estimate_size
from byron.status import REGISTERED as registered  # noqa: F401
from byron.tools.graph import fasten_subtree_parameters  # noqa: F401
from byron.tools.providers import provide_tags as provide_tags  # noqa: F403
from byron.user_messages.messaging import ByronFriendlyWarning, ByronKnownBugWarning, logger  # noqa: F401

#############################################################################
# Patch names to ease debugging and visualization

# noinspection PyUnresolvedReferences

#############################################################################
# Welcome!


def _machine_description() -> tuple[str, str]:
    """Two lines: the host (processor, cores, memory) and Python on the OS.

    The packages and the files that give less are skipped, never an error:
    psutil if available, else `os` and, on Linux, `/proc`.
    """
    # NOTE[GX]: new, for the welcome (22-dec-2026)
    import os
    import platform
    import re
    import subprocess
    import sysconfig
    from pathlib import Path

    # the processor: platform.processor() is empty or just 'arm' on many systems
    cpu = ''
    try:
        if platform.system() == 'Darwin':
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            cpu = subprocess.run(
                ['sysctl', '-n', 'machdep.cpu.brand_string'],
                capture_output=True,
                encoding='utf-8',
                errors='replace',
                timeout=2,
            ).stdout.strip()
        elif platform.system() == 'Linux':
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            info = Path('/proc/cpuinfo').read_text(encoding='utf-8')
            cpu = re.search(r'^model name\s*:\s*(.+)$', info, re.M)[1].strip()
    except Exception:
        pass
    # the architecture is the fallback when the name of the processor is unknown
    hardware = [cpu or platform.processor() or platform.machine()]

    # cores and memory
    physical = logical = memory = None
    try:
        import psutil

        physical, logical = psutil.cpu_count(logical=False), psutil.cpu_count(logical=True)
        memory = psutil.virtual_memory().total
    except Exception:
        logical = os.cpu_count()
        try:
            memory = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
        except Exception:
            try:
                # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
                info = Path('/proc/meminfo').read_text(encoding='utf-8')
                memory = int(re.search(r'^MemTotal:\s*(\d+) kB', info, re.M)[1]) * 1024
            except Exception:
                pass
    if logical:
        hardware.append(
            f'{physical} cores ({logical} threads)' if physical and physical != logical else f'{logical} cores'
        )
    if memory:
        hardware[-1] += f' with {memory / 2**30:,.0f} GiB RAM'
    # NOTE[GX]: two lines, the host and the environment, instead of one; a
    # free-threaded build of Python is said to be so (27-dec-2026)
    python = f'Python {platform.python_version()}'
    if sysconfig.get_config_var('Py_GIL_DISABLED'):
        python += ' (free-threaded)'
    return f"Host: {', '.join(hardware)}", f'Env:  {python} on {platform.system()} {platform.release()}'


def _settings_description() -> str:
    """One line on the mode: paranoia, hints and profile.

    A profile picked by 'auto' is marked as guessed. The friendly warnings
    are off with `-O`, since they are issued inside `assert`s, or if a warnings
    filter ignores `ByronFriendlyWarning`.
    """
    # NOTE[GX]: new, for the welcome (27-dec-2026)
    import warnings

    name, _, auto = str(current_profile()).partition(' ')  # e.g., 'debug (auto)'
    guessed = ' (guessed)' if auto else ''
    # the first filter on every message and module of the category wins
    action = next(
        (
            action
            for action, message, category, module, line in warnings.filters
            if message is None and module is None and not line and issubclass(ByronFriendlyWarning, category)
        ),
        'default',
    )
    paranoia = 'Paranoid' if paranoia_mode else 'Not paranoid'
    friendly = 'with' if paranoia_mode and action != 'ignore' else 'without'
    return f'Mode: {paranoia}, {friendly} friendly warnings · {name} profile{guessed}'


def _log_description(symbol: str = '⚠️') -> str:
    """One line on the logging: level, handler and progress bars.

    Parameters
    ----------
    symbol
        The mark of the warning, shown if Byron's handler is not attached to
        the logger 'byron'.
    """
    # NOTE[GX]: new, for the welcome (27-dec-2026)
    from logging import getLevelName

    level = logging.logger.getEffectiveLevel()  # maybe set on the root logger
    handled = logging._handler in logging.logger.handlers
    warning = '' if handled else f' ({symbol} not handled by Byron)'
    bars = 'showing progress bars'
    if level > logging.INFO:
        bars = 'not ' + bars  # the level already says why
    elif logging._no_bars_reason:
        bars = f'not {bars} ({logging._no_bars_reason})'
    return f'Log:  Level {getLevelName(level)}{warning} · {bars}'


def welcome(*, file: TextIO | None = None) -> None:
    """Prints the welcome banner.

    It is printed, not logged: no level hides it, and the handlers of the
    application do not receive it.

    Parameters
    ----------
    file
        The text stream to print on. With None, the default, it is
        `sys.stderr` in a script, and the output of the cell, with the
        portrait of Lord Byron, in a notebook.
    """
    # NOTE[GX]: printed on a stream instead of logged at a level (27-dec-2026)
    import re

    v, d = __version__.rsplit(".", maxsplit=1)
    # the symbol © in the text shown; __copyright__ keeps (c)
    copyright_ = __copyright__.replace('(c)', '©')
    # NOTE[GX]: the mode, the host and the environment, one per line
    # (27-dec-2026)
    # NOTE[GX]: a line on the logging; a stream that cannot encode the symbol,
    # e.g., redirected on Windows, gets '!!' (27-dec-2026)
    from sys import stderr, stdout

    from rich.markup import escape as escape_markup

    try:
        symbol = '⚠️'
        symbol.encode(getattr(file or stderr, 'encoding', None) or 'utf-8')
    except (LookupError, UnicodeEncodeError):
        symbol = '!!'
    details = [_settings_description(), _log_description(symbol), *_machine_description()]
    # NOTE[GX]: the labels are dimmed (27-dec-2026)
    labels = re.compile('^(Mode:|Log:|Host:|Env:)')
    __welcome__ = "\n".join(
        [
            f'[bold]This is Byron v{v} [italic]"{__codename__}"[/italic] ({d} @ {__date__})[/]',
            f"[bold]{copyright_}[/]",
            *(labels.sub(r'[dim]\1[/]', escape_markup(line)) for line in details),
        ]
    ).replace('not handled by Byron', '[u]not[/u] handled by Byron')

    if notebook_mode and file is None:
        # NOTE[GX]: show the portrait of Lord Byron beside the text, as HTML
        # (20-dec-2026)
        from html import escape

        from IPython.display import HTML, display

        from byron._portrait import PORTRAIT_PNG_BASE64

        text = (
            f'<b>This is Byron v{escape(v)} <i>"{escape(__codename__)}"</i> ({escape(d)} @ {escape(__date__)})</b>'
            + f'<br><b>{escape(copyright_)}</b>'
            + ''.join('<br>' + labels.sub(r'<span style="opacity: 0.6">\1</span>', escape(line)) for line in details)
        ).replace('not handled by Byron', '<u>not</u> handled by Byron')
        display(
            HTML(
                '<div style="display: flex; align-items: center; gap: 1em;">'
                + f'<img src="data:image/png;base64,{PORTRAIT_PNG_BASE64}" alt="Lord Byron"'
                + ' style="height: 128px; image-rendering: pixelated; border-radius: 8px;">'
                + f'<div style="font-family: monospace; white-space: pre-wrap;">{text}</div></div>'
            )
        )
    else:
        from rich.console import Console

        stdout.flush()  # keeps the order with what was printed before
        # plain text unless the stream is a terminal; never wrapped, and never
        # sent to the output of a notebook when a stream is given
        console = Console(file=file or stderr, force_jupyter=False, highlight=False, soft_wrap=True)
        console.print(__welcome__)


def _is_bare_import() -> bool:
    """Tells whether a bare `import byron` is loading the package.

    The frame of the statement being executed is the first on the stack whose
    current instruction is an import: it must import 'byron' itself, and then
    store it, unlike `from byron import ...`. It relies on the bytecode of
    CPython: if the frames cannot be read, the import is not bare.

    Returns
    -------
    bool
        True for `import byron` and `import byron as ...` only.
    """
    # NOTE[GX]: new, only a bare 'import byron' shows the welcome (27-dec-2026)
    import dis
    import sys

    try:
        frame = sys._getframe()
    except (AttributeError, ValueError):  # no sys._getframe, or no frame
        return False
    while frame is not None:
        if frame.f_code.co_code[frame.f_lasti] == dis.opmap['IMPORT_NAME']:
            instructions = dis.get_instructions(frame.f_code)
            statement = next(i for i in instructions if i.offset == frame.f_lasti)
            return statement.argval == 'byron' and next(instructions).opname.startswith('STORE_')
        frame = frame.f_back
    return False


#############################################################################
# Warnings

# NOTE[GX]: the warnings on the missing optional packages moved to
# profiles._package_warnings, shown in the profiles 'notebook' and 'debug'
# only (19-dec-2026)

#############################################################################
# Profile

# A plain 'import byron' applies the profile 'auto'; 'from byron.debug import
# byron' and the like apply theirs after it, see byron.profiles
# NOTE[GX]: the logging is set up here, not by the module logging, since its
# warning needs the profiles; a logging already set up is left as it is
# (27-dec-2026)
logging.setup_logger(force=False)
profiles.apply_profile('auto')

#############################################################################
# Automatic welcome

# NOTE[GX]: only a bare 'import byron' shows the welcome, not child processes
# nor pytest (27-dec-2026)
if main_process and not test_mode and _is_bare_import():
    welcome()
