# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Builds the examples of the pages of genetic operators.

The pages are `docs/book/initializers.md`, `docs/book/mutations.md` and
`docs/book/crossovers.md`. Every individual of these pages is generated or
changed here by the built-in operators, and drawn by the functions behind
`as_lgp` and `as_forest`. For each example, the first seed giving a readable
result is used.

The seeds, the arguments of the operators and the settings of the figures are
saved in `parameters.json`, beside this file: a later run tries the saved seed
of each example first, and searches again only if it is no longer accepted.
Delete the file to search from scratch.

Run from the top of the repository; the figures are written beside this file::

    uv run python docs/book/figures/make_figures.py
"""

import json
import platform
import re
from collections.abc import Callable
from itertools import chain
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use('agg')

import matplotlib.pyplot as plt

import byron
from byron import logging as byron_logging
from byron.classes._individual_as import forest_figure, lgp_figure
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.global_symbols import FRAME, MACRO
from byron.tools.selector import select_nodes

FIGURES = Path(__file__).parent
PARAMETERS = FIGURES / 'parameters.json'

# sizes in inches: (base, per column) and (base, per row) for the LGP; least
# width, width per macro, and height for the forest
LGP_WIDTH, LGP_HEIGHT = (1.5, 2.2), (0.8, 0.55)
FOREST_MIN_WIDTH, FOREST_MACRO_WIDTH, FOREST_HEIGHT = 5.0, 0.45, 3.5
SVG_SETTINGS = {'svg.fonttype': 'none', 'svg.hashsalt': 'byron'}

# the seeds of a previous run, and how each example of this one was built
_saved_seeds: dict[str, int] = dict()
_record: dict[str, dict[str, Any]] = dict()

# NOTE[CC]: larger grammars, so that reorderings and exchanges involve at
# least four elements (25-dec-2026)
# =[ GRAMMARS ]===============================================================


def _make_program() -> type:
    """A toy assembly program: a body, and the procedures that it calls."""
    register = byron.g.choice_parameter(['ax', 'bx', 'cx', 'dx'])
    mov = byron.g.macro('mov {r}, {n}', r=register, n=byron.g.integer_parameter(0, 100))
    inc = byron.g.macro('inc {r}', r=register)
    dec = byron.g.macro('dec {r}', r=register)
    add = byron.g.macro('add {r}, {s}', r=register, s=register)
    jnz = byron.g.macro('jnz {t}', t=byron.g.local_reference(backward=True, loop=False, forward=False))
    procedure = byron.g.sequence([byron.g.bunch([mov, inc, dec, add], size=(2, 5)), 'ret'])
    call = byron.g.macro('call {p}', p=byron.g.global_reference(procedure, creative_zeal=1))
    return byron.g.sequence([byron.g.bunch([mov, inc, dec, add, jnz, call], size=(5, 9)), 'halt'])


def _make_numbers() -> type:
    """A few lines with numeric, array and shared parameters."""
    step = byron.g.make_shared_parameter(byron.g.integer_parameter(1, 10))
    return byron.g.sequence(
        [
            byron.g.macro('x = {x:.2f}', x=byron.g.float_parameter(0, 1)),
            byron.g.macro('w = [{w}]', w=byron.g.float_array_parameter(0, 1, 4, sep=', ')),
            byron.g.macro('mask = 0b{m}', m=byron.g.array_parameter('01', 16)),
            byron.g.macro('a += {k}', k=step),
            byron.g.macro('b -= {k}', k=step),
            byron.g.macro('c ^= {k}', k=step),
        ]
    )


def _make_choices() -> type:
    """A few lines with the three kinds of alternatives."""
    register = byron.g.choice_parameter(['ax', 'bx', 'cx', 'dx'])
    number = byron.g.integer_parameter(0, 100)
    step = byron.g.macro('inc {r}', r=register) | byron.g.macro('dec {r}', r=register)
    push = byron.g.macro('push {x}', x=register | number)
    loop = byron.g.sequence(['repeat', step, 'until zero'])
    test = byron.g.sequence(['if zero', step, 'endif'])
    return byron.g.sequence([push, step, push, loop | test, step, push])


def _make_sections() -> type:
    """Four blocks in a frame bunch, which may be put in any order."""
    register = byron.g.choice_parameter(['ax', 'bx', 'cx', 'dx'])
    inc = byron.g.macro('inc {r}', r=register)
    dec = byron.g.macro('dec {r}', r=register)
    loop = byron.g.sequence(['repeat', inc, 'until zero'])
    test = byron.g.sequence(['if zero', dec, 'endif'])
    return byron.g.sequence([byron.g.bunch([loop, test], size=4), 'halt'])


def _make_block() -> type:
    """A statement whose body is a frame parameter."""
    register = byron.g.choice_parameter(['ax', 'bx', 'cx', 'dx'])
    mov = byron.g.macro('mov {r}, {n}', r=register, n=byron.g.integer_parameter(0, 100))
    inc = byron.g.macro('inc {r}', r=register)
    dec = byron.g.macro('dec {r}', r=register)
    body = byron.g.bunch([mov, inc, dec], size=(3, 5))
    when = byron.g.macro('if {r} {{\n{body}}}', r=register, body=byron.g.frame_parameter(body, strip=False))
    return byron.g.sequence([mov, when, 'halt'])


# =[ DUMPS ]==================================================================


def dump(individual: Any) -> str:
    """The phenotype of an individual, numbered as its figures, no header."""
    canonic = individual.canonic_representation
    return canonic.dump({'$dump_header': False}).rstrip()


def _lines(text: str) -> list[str]:
    """The lines of a dump without labels, and with anonymous targets."""
    return [re.sub(r'n\d+', 'L', line) for line in text.splitlines() if not re.fullmatch(r'n\d+:', line)]


def _body(text: str) -> list[str]:
    """The instructions of the body of a toy assembly program."""
    lines = _lines(text)
    return lines[: lines.index('halt')]


def _procedures(text: str) -> list[str]:
    """The lines of the procedures of a toy assembly program."""
    lines = _lines(text)
    return lines[lines.index('halt') + 1 :]


def _ops(lines: list[str]) -> list[str]:
    """The mnemonics of some instructions."""
    return [line.split()[0] for line in lines]


def _target(text: str) -> int:
    """The position in the body of the instruction that `jnz` jumps to."""
    label = re.search(r'jnz (n\d+)', text)
    assert label, f"no jnz in {text!r}"
    before = text[: text.index(f'\n{label[1]}:') if f'\n{label[1]}:' in text else 0]
    return len(_body(before + '\nhalt')) if before else 0


def _changed(old: list[str], new: list[str]) -> list[int]:
    """The positions where two lists of the same length differ."""
    return [i for i, (a, b) in enumerate(zip(old, new)) if a != b] if len(old) == len(new) else []


# =[ FIGURES ]================================================================


def draw(individual: Any, name: str, colors_of: dict[str, dict[str, int]]) -> None:
    """Saves the LGP and the forest of an individual as two SVG files.

    The colors follow the class of each element, the same in all the figures
    that share `colors_of`, unlike those of `as_lgp` and `as_forest`.
    """
    canonic = individual.canonic_representation
    G = canonic.G
    colors = dict()
    for n in G:
        element = G.nodes[n]['_selement']
        known = colors_of.setdefault('frames' if G.nodes[n].get('_type') == FRAME else 'macros', dict())
        colors[n] = known.setdefault(element.__class__.BYRON_CLASS_ID, len(known))
    texts = {
        n: NodeView(NodeReference(canonic.genome, n)).safe_dump
        for n in select_nodes(G, kind=MACRO, include_zero=True, order='genome')
    }

    figure = lgp_figure(G, colors, texts)
    axes = figure.axes[0]
    lanes = canonic._lgp_columns()[0]
    columns, rows = len(lanes), max(len(lane) for lane in lanes)
    figure.set_size_inches(LGP_WIDTH[0] + LGP_WIDTH[1] * columns, LGP_HEIGHT[0] + LGP_HEIGHT[1] * rows)
    axes.set_xlim(-0.4, columns - 0.4)
    _save(figure, f'{name}-lgp')

    figure = forest_figure(G, colors, texts=texts)
    macros = sum(1 for _ in select_nodes(G, kind=MACRO))
    figure.set_size_inches(max(FOREST_MIN_WIDTH, FOREST_MACRO_WIDTH * macros), FOREST_HEIGHT)
    _widen(figure)
    _save(figure, f'{name}-forest')


def _widen(figure: Any) -> None:
    """Widens a figure until no two of its labels overlap."""
    labels = figure.axes[0].texts
    for _ in range(30):
        figure.canvas.draw()
        boxes = [label.get_window_extent().padded(3) for label in labels]
        if not any(a.overlaps(b) for i, a in enumerate(boxes) for b in boxes[i + 1 :]):
            return
        width, height = figure.get_size_inches()
        figure.set_size_inches(1.1 * width, height)
    byron_logging.warning("make_figures: Some labels still overlap")


def _save(figure: Any, name: str) -> None:
    """Writes a figure as a reproducible SVG file."""
    figure.savefig(FIGURES / f'{name}.svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(figure)


# =[ EXAMPLES ]===============================================================


def _search(make: Callable[[], Any], accept: Callable[[Any], bool], name: str) -> Any:
    """The first result of `make`, over the seeds, that `accept` takes."""
    byron_logging.info("make_figures: Building %r", name)
    saved = [_saved_seeds[name]] if name in _saved_seeds else []
    for seed in chain(saved, range(200_000)):
        byron.rrandom.seed(seed)
        result = make()
        if result is not None and accept(result):
            if saved and seed != saved[0]:
                byron_logging.warning("make_figures: The saved seed of %r is not accepted any more", name)
            _record[name] = {'seed': seed}
            return result
    raise RuntimeError(f"no readable example for {name!r}: expected at least one seed to give it")


def _generate(top: type, accept: Callable[[str], bool], name: str) -> Any:
    """A random individual whose dump is accepted."""

    def make() -> Any:
        offspring = byron.op.random_individual(top)
        return offspring[0] if offspring else None

    individual = _search(make, lambda i: accept(dump(i)), name)
    _record[name] |= {'operator': 'random_individual', 'parents': [], 'arguments': dict()}
    return individual


def _apply(name: str, parents: list[Any], accept: Callable[..., bool], **kwargs: Any) -> list[Any]:
    """The offspring of an operator, when the dumps are accepted."""
    operator = getattr(byron.op, name)

    def make() -> Any:
        offspring = operator(*parents, **kwargs)
        return offspring if len(offspring) == len(parents) else None

    result = _search(make, lambda offspring: accept(*map(dump, offspring)), name)
    _record[name] |= {'operator': name, 'parents': [], 'arguments': kwargs}
    return result


def build() -> dict[str, list[Any]]:
    """Builds all the individuals of the pages.

    Returns
    -------
    dict[str, list[Any]]
        For each parent, `[individual]`; for each operator, its offspring.
    """
    program, numbers, choices = _make_program(), _make_numbers(), _make_choices()
    sections, block = _make_sections(), _make_block()

    def is_parent_a(text: str) -> bool:
        body, procedures = _body(text), _procedures(text)
        return (
            sorted(_ops(body)) == ['add', 'call', 'dec', 'inc', 'jnz', 'mov']
            and _ops(body)[3] == 'jnz'
            and len(procedures) == 4
            and _target(text) == 2
        )

    a = _generate(program, is_parent_a, 'A')
    A = dump(a)

    def is_parent_b(text: str) -> bool:
        body, procedures = _body(text), _procedures(text)
        return (
            len(body) == 6
            and _ops(body).count('call') == 1
            and 'jnz' not in _ops(body)
            and len(procedures) == 3
            and not set(body) - {'call L'} & set(_body(A))
            and len(set(body)) == 6
        )

    b = _generate(program, is_parent_b, 'B')

    def is_parent_e(text: str) -> bool:
        body, procedures = _body(text), _procedures(text)
        return (
            len(body) == 5
            and _ops(body).count('call') == 2
            and 'jnz' not in _ops(body)
            and procedures.count('ret') == 2
            and len(procedures) == 6
            and procedures[:3] != procedures[3:]
        )

    e = _generate(program, is_parent_e, 'E')
    E = dump(e)
    n = _generate(numbers, lambda t: True, 'N')
    N = dump(n)

    def is_parent_c(text: str) -> bool:
        lines = text.splitlines()
        return (
            re.fullmatch(r'push [a-d]x', lines[0]) is not None
            and re.fullmatch(r'push \d+', lines[2]) is not None
            and lines[1].startswith('inc')
            and lines[3] == 'repeat'
        )

    c = _generate(choices, is_parent_c, 'C')
    C = dump(c).splitlines()

    def blocks(text: str) -> list[str]:
        lines = text.splitlines()[:-1]
        return ['/'.join(lines[i : i + 3]) for i in range(0, len(lines), 3)]

    f = _generate(sections, lambda t: len(set(blocks(t))) == 4, 'F')
    F = blocks(dump(f))
    d = _generate(block, lambda t: len(t.splitlines()) == 6 + 1 and len(set(t.splitlines())) == 7, 'D')
    D = dump(d).splitlines()

    result = {'a': [a], 'b': [b], 'e': [e], 'n': [n], 'c': [c], 'f': [f], 'd': [d]}

    labels = {id(a): 'A', id(b): 'B', id(e): 'E', id(n): 'N', id(c): 'C', id(f): 'F', id(d): 'D'}

    def mutate(name: str, parent: Any, accept: Callable[[str], bool], **kwargs: Any) -> None:
        result[name] = _apply(name, [parent], accept, **kwargs)
        _record[name]['parents'] = [labels[id(parent)]]

    body, procedures = _body(A), _procedures(A)

    def one_line(text: str, mnemonic: str) -> bool:
        changed = _changed(body, _body(text))
        return _procedures(text) == procedures and len(changed) == 1 and _ops(body)[changed[0]] == mnemonic

    def without(lines: list[str], i: int) -> list[str]:
        return lines[:i] + lines[i + 1 :]

    mutate(
        'add_macro_to_bunch',
        a,
        lambda t: (
            len(_body(t)) == 7 and _procedures(t) == procedures and any(without(_body(t), i) == body for i in (1, 2))
        ),
    )
    mutate(
        'remove_macro_from_bunch',
        a,
        lambda t: _procedures(t) == procedures and any(without(body, i) == _body(t) for i in (0, 1)),
    )
    mutate(
        'shuffle_macrobunch',
        a,
        lambda t: (
            sorted(_body(t)) == sorted(body) and len(_changed(body, _body(t))) >= 4 and _procedures(t) == procedures
        ),
    )
    mutate('parameter_mutation_integer', a, lambda t: one_line(t, 'mov'))
    mutate('parameter_mutation_choice', a, lambda t: one_line(t, 'inc'))
    mutate('parameter_mutation_local_reference', a, lambda t: _body(t) == body and _target(t) == 0)
    mutate(
        'parameter_mutation_any',
        a,
        lambda t: _body(t) == body and len(_changed(procedures, _procedures(t))) == 1,
    )

    calls, two = _body(E), _procedures(E)
    mutate('parameter_mutation_global_reference', e, lambda t: _body(t) == calls and _procedures(t).count('ret') == 1)
    mutate(
        'parameter_mutation_structural',
        e,
        lambda t: (
            _body(t) == calls
            and _procedures(t).count('ret') == 2
            and _procedures(t) != two
            and sorted(_procedures(t)) != sorted(two)
        ),
    )

    lines = N.splitlines()

    def only(rows: list[int]) -> Callable[[str], bool]:
        return lambda t: _changed(lines, t.splitlines()) == rows

    def some_bits(t: str) -> bool:
        flipped = sum(x != y for x, y in zip(lines[2], t.splitlines()[2]))
        return only([2])(t) and 3 <= flipped <= 5

    mutate('parameter_mutation_float', n, only([0]))
    mutate('parameter_mutation_float_array', n, only([1]))
    mutate('parameter_mutation_array', n, some_bits, strength=0.3)
    mutate('parameter_mutation_shared', n, only([3, 4, 5]))

    mutate(
        'shuffle_frame',
        f,
        lambda t: sorted(blocks(t)) == sorted(F) and len(_changed(F, blocks(t))) == 4,
    )
    mutate(
        'macro_alternative_mutation',
        c,
        lambda t: _changed(C, t.splitlines()) == [1] and t.splitlines()[1].startswith('dec'),
    )
    mutate('frame_alternative_mutation', c, lambda t: t.splitlines()[:3] == C[:3] and t.splitlines()[3] == 'if zero')
    mutate(
        'parameter_alternative_mutation',
        c,
        lambda t: _changed(C, t.splitlines()) == [0] and re.fullmatch(r'push \d+', t.splitlines()[0]) is not None,
    )
    mutate(
        'parameter_mutation_frame',
        d,
        lambda t: (
            t.splitlines()[:2] == D[:2]
            and len(t.splitlines()) == len(D)
            and len(_changed(D, t.splitlines())) >= 3
            and t.splitlines()[-1] == 'halt'
        ),
    )

    # =[ CROSSOVERS ]=====================================================
    B = dump(b)
    pa, pb = _body(A), _body(B)

    def crossover(name: str, accept: Callable[[str, str], bool], **kwargs: Any) -> None:
        def is_clean(x: str, y: str) -> bool:
            # one procedure in each offspring, i.e., one call
            return all(_procedures(t).count('ret') == 1 for t in (x, y)) and accept(x, y)

        result[name] = _apply(name, [a, b], is_clean, **kwargs)
        _record[name]['parents'] = ['A', 'B']

    size = len(pa)

    def exchanged(x: str, y: str) -> list[int] | None:
        """The positions swapped between the bodies, `None` if not a swap."""
        bx, by = _body(x), _body(y)
        if not len(bx) == len(by) == size:
            return None
        swapped = [i for i in range(size) if bx[i] != pa[i]]
        legal = all(
            bx[i] == (pb if i in swapped else pa)[i] and by[i] == (pa if i in swapped else pb)[i] for i in range(size)
        )
        return swapped if legal else None

    def scattered(x: str, y: str, least: int) -> bool:
        """Tells if at least `least` positions, not a block, are swapped."""
        swapped = exchanged(x, y)
        return swapped is not None and len(swapped) >= least and swapped[-1] - swapped[0] >= len(swapped)

    # the cuts that leave at least two macros on each side of them
    cuts = range(2, size - 1)

    crossover('macro_bunch_swap_exact', lambda x, y: scattered(x, y, 2), strength=0.3)
    crossover(
        'macro_bunch_one_cut_equal_exact',
        lambda x, y: any(_body(x) == pa[:k] + pb[k:] and _body(y) == pb[:k] + pa[k:] for k in cuts),
    )
    crossover(
        'macro_bunch_one_cut_different_exact',
        lambda x, y: any(
            _body(x) == pa[:i] + pb[j:] and _body(y) == pb[:j] + pa[i:] for i in cuts for j in cuts if i != j
        ),
    )
    crossover(
        'macro_bunch_two_cut_exact',
        lambda x, y: any(
            _body(x) == pa[:i] + pb[k:m] + pa[j:] and _body(y) == pb[:k] + pa[i:j] + pb[m:]
            for i in range(1, size - 2)
            for j in range(i + 2, size)
            for k in range(1, size - 2)
            for m in range(k + 2, size)
            if j - i != m - k
        ),
    )
    crossover('macro_bunch_uniform_exact', lambda x, y: scattered(x, y, 3))
    result['swap_frame_exact'] = _apply(
        'swap_frame_exact',
        [a, b],
        lambda x, y: (
            _body(x) == pa and _body(y) == pb and _procedures(x) == _procedures(B) and _procedures(y) == _procedures(A)
        ),
    )
    _record['swap_frame_exact']['parents'] = ['A', 'B']
    return result


def _save_parameters() -> None:
    """Saves what is needed to build the same examples again."""
    parameters = {
        'versions': {
            'byron': byron.__version__,
            'python': platform.python_version(),
            'matplotlib': matplotlib.__version__,
        },
        'figures': {
            'lgp_width': LGP_WIDTH,
            'lgp_height': LGP_HEIGHT,
            'forest_min_width': FOREST_MIN_WIDTH,
            'forest_macro_width': FOREST_MACRO_WIDTH,
            'forest_height': FOREST_HEIGHT,
            **SVG_SETTINGS,
        },
        'examples': _record,
    }
    PARAMETERS.write_text(json.dumps(parameters, indent=2) + '\n', encoding='utf-8')


def main() -> None:
    """Builds the examples, prints their dumps and saves their figures."""
    plt.rcParams.update(SVG_SETTINGS)
    if PARAMETERS.is_file():
        saved = json.loads(PARAMETERS.read_text(encoding='utf-8'))
        _saved_seeds.update({name: example['seed'] for name, example in saved['examples'].items()})
    examples = build()
    _save_parameters()
    colors_of: dict[str, dict[str, dict[str, int]]] = dict()
    for name, individuals in examples.items():
        for i, individual in enumerate(individuals):
            key = f'{name}-{i + 1}' if len(individuals) > 1 else name
            draw(individual, key.replace('_', '-'), colors_of.setdefault(str(individual.top_frame), dict()))
            print(f"=== {key}\n{dump(individual)}")


if __name__ == '__main__':
    main()
