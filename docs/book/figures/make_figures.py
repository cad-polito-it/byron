# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Builds the examples of `docs/book/genetic-operators.md`.

Every individual of the page is generated or changed here by the built-in
operators, and drawn by the functions behind `as_lgp` and `as_forest`. For
each example, the first seed giving a readable result is used.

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

# =[ GRAMMARS ]===============================================================


def _make_program() -> type:
    """A toy assembly program: a body, and the procedures that it calls."""
    register = byron.f.choice_parameter(['ax', 'bx', 'cx', 'dx'])
    mov = byron.f.macro('mov {r}, {n}', r=register, n=byron.f.integer_parameter(0, 100))
    inc = byron.f.macro('inc {r}', r=register)
    jnz = byron.f.macro('jnz {t}', t=byron.f.local_reference(backward=True, loop=False, forward=False))
    procedure = byron.f.sequence([byron.f.bunch([mov, inc], size=(1, 4)), 'ret'])
    call = byron.f.macro('call {p}', p=byron.f.global_reference(procedure, creative_zeal=1))
    return byron.f.sequence([byron.f.bunch([mov, inc, jnz, call], size=(2, 7)), 'halt'])


def _make_numbers() -> type:
    """A few lines with numeric, array and shared parameters."""
    step = byron.f.make_shared_parameter(byron.f.integer_parameter(1, 10))
    return byron.f.sequence(
        [
            byron.f.macro('x = {x:.2f}', x=byron.f.float_parameter(0, 1)),
            byron.f.macro('w = [{w}]', w=byron.f.float_array_parameter(0, 1, 2, sep=', ')),
            byron.f.macro('mask = 0b{m}', m=byron.f.array_parameter('01', 8)),
            byron.f.macro('a += {k}', k=step),
            byron.f.macro('b -= {k}', k=step),
        ]
    )


def _make_choices() -> type:
    """A few lines with the three kinds of alternatives."""
    register = byron.f.choice_parameter(['ax', 'bx', 'cx', 'dx'])
    number = byron.f.integer_parameter(0, 100)
    step = byron.f.macro('inc {r}', r=register) | byron.f.macro('dec {r}', r=register)
    push = byron.f.macro('push {x}', x=register | number)
    loop = byron.f.sequence(['repeat', step, 'until zero'])
    test = byron.f.sequence(['if zero', step, 'endif'])
    return byron.f.sequence([push, step, push, loop | test])


def _make_block() -> type:
    """A statement whose body is a frame parameter."""
    register = byron.f.choice_parameter(['ax', 'bx', 'cx', 'dx'])
    mov = byron.f.macro('mov {r}, {n}', r=register, n=byron.f.integer_parameter(0, 100))
    inc = byron.f.macro('inc {r}', r=register)
    body = byron.f.bunch([mov, inc], size=(1, 4))
    when = byron.f.macro('if {r} {{\n{body}}}', r=register, body=byron.f.frame_parameter(body, strip=False))
    return byron.f.sequence([mov, when, 'halt'])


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
    """Builds all the individuals of the page.

    Returns
    -------
    dict[str, list[Any]]
        For each parent, `[individual]`; for each operator, its offspring.
    """
    program, numbers, choices, block = _make_program(), _make_numbers(), _make_choices(), _make_block()

    def is_parent_a(text: str) -> bool:
        body, procedures = _body(text), _procedures(text)
        return (
            _ops(body) == ['mov', 'inc', 'jnz', 'call']
            and _ops(procedures) == ['mov', 'inc', 'ret']
            and _target(text) == 1
            and body[:2] != procedures[:2]
        )

    a = _generate(program, is_parent_a, 'A')
    A = dump(a)

    def is_parent_b(text: str) -> bool:
        body, procedures = _body(text), _procedures(text)
        return (
            _ops(body) == ['inc', 'mov', 'inc', 'call']
            and _ops(procedures) in (['inc', 'ret'], ['mov', 'ret'])
            and not set(body) - {'call L'} & set(_body(A))
            and len(set(body)) == 4
        )

    b = _generate(program, is_parent_b, 'B')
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
    d = _generate(block, lambda t: _ops(t.splitlines()) == ['mov', 'if', 'mov', 'inc', '}', 'halt'], 'D')
    D = dump(d).splitlines()

    result = {'a': [a], 'b': [b], 'n': [n], 'c': [c], 'd': [d]}

    labels = {id(a): 'A', id(b): 'B', id(n): 'N', id(c): 'C', id(d): 'D'}

    def mutate(name: str, parent: Any, accept: Callable[[str], bool], **kwargs: Any) -> None:
        result[name] = _apply(name, [parent], accept, **kwargs)
        _record[name]['parents'] = [labels[id(parent)]]

    body, procedures = _body(A), _procedures(A)

    def one_line(text: str, mnemonic: str) -> bool:
        changed = _changed(body, _body(text))
        return _procedures(text) == procedures and len(changed) == 1 and _ops(body)[changed[0]] == mnemonic

    mutate(
        'add_macro_to_bunch',
        a,
        lambda t: len(_body(t)) == 5 and _ops(_body(t))[2] == 'mov' and _procedures(t) == procedures,
    )
    mutate(
        'remove_macro_from_bunch',
        a,
        lambda t: _body(t) == body[1:] and _procedures(t) == procedures,
    )
    mutate(
        'shuffle_macrobunch',
        a,
        lambda t: _body(t) == [body[1], body[0], body[2], body[3]] and _procedures(t) == procedures,
    )
    mutate('parameter_mutation_integer', a, lambda t: one_line(t, 'mov'))
    mutate('parameter_mutation_choice', a, lambda t: one_line(t, 'inc'))
    mutate('parameter_mutation_local_reference', a, lambda t: _body(t) == body and _target(t) == 0)
    mutate('parameter_mutation_global_reference', a, lambda t: _body(t) == body and _procedures(t) != procedures)
    other = _procedures(dump(result['parameter_mutation_global_reference'][0]))
    mutate(
        'parameter_mutation_structural',
        a,
        lambda t: _body(t) == body and _procedures(t) not in (procedures, other),
    )
    mutate(
        'parameter_mutation_any',
        a,
        lambda t: _body(t) == body and len(_changed(procedures, _procedures(t))) == 1,
    )

    lines = N.splitlines()

    def only(rows: list[int]) -> Callable[[str], bool]:
        return lambda t: _changed(lines, t.splitlines()) == rows

    mutate('parameter_mutation_float', n, only([0]))
    mutate('parameter_mutation_float_array', n, only([1]))
    mutate('parameter_mutation_array', n, only([2]), strength=0.3)
    mutate('parameter_mutation_shared', n, only([3, 4]))

    mutate('shuffle_frame', c, lambda t: t.splitlines()[:3] == [C[2], C[1], C[0]] and t.splitlines()[3:] == C[3:])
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
        lambda t: t.splitlines()[:2] == D[:2] and _ops(t.splitlines()) == ['mov', 'if', 'inc', 'mov', '}', 'halt'],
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

    crossover(
        'macro_bunch_swap_exact',
        lambda x, y: _body(x) == [pa[0], pb[1], pa[2], pa[3]] and _body(y) == [pb[0], pa[1], pb[2], pb[3]],
        strength=0.3,
    )
    crossover(
        'macro_bunch_one_cut_equal_exact',
        lambda x, y: _body(x) == pa[:2] + pb[2:] and _body(y) == pb[:2] + pa[2:],
    )
    crossover(
        'macro_bunch_one_cut_different_exact',
        lambda x, y: _body(x) == pa[:3] + pb[1:] and _body(y) == pb[:1] + pa[3:],
    )
    crossover(
        'macro_bunch_two_cut_exact',
        lambda x, y: _body(x) == pa[:1] + pb[1:2] + pa[3:] and _body(y) == pb[:1] + pa[1:3] + pb[2:],
    )
    crossover(
        'macro_bunch_uniform_exact',
        lambda x, y: _body(x) == [pb[0], pa[1], pb[2], pa[3]] and _body(y) == [pa[0], pb[1], pa[2], pb[3]],
    )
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
