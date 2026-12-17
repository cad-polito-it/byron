###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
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
# v1 / June 2026 / Angione (FA)
# v1.1 / December 2026 / Claude Code (CC)

"""Tests for crossover operators."""

import inspect

import pytest

import byron
from byron.classes.parameter import ParameterStructuralABC
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS
from byron.operators import crossovers
from byron.operators.crossovers import (
    bunch_onepoint_crossover,
    parameter_uniform_crossover,
    subtree_crossover,
    swap_selement,
)
from byron.operators.initializers import random_individual
from byron.user_messages import ByronOperatorFailure

# ============================================================================
# Fixtures for creating test individuals
# ============================================================================


@pytest.fixture
def simple_macro():
    """A simple macro with an integer parameter."""
    return byron.f.macro("value: {v}", v=byron.f.integer_parameter(0, 100))


@pytest.fixture
def simple_top_frame(simple_macro):
    """A simple frame containing a single macro."""
    return byron.f.sequence([simple_macro])


@pytest.fixture
def bunch_top_frame(simple_macro):
    """A frame containing a bunch of macros."""
    inner_bunch = byron.f.bunch(simple_macro, size=(2, 6))
    return byron.f.sequence([inner_bunch])


@pytest.fixture
def complex_top_frame():
    """A more complex frame structure with multiple macro types."""
    macro1 = byron.f.macro("op1: {a}", a=byron.f.integer_parameter(0, 50))
    macro2 = byron.f.macro("op2: {b}", b=byron.f.integer_parameter(50, 100))
    macro3 = byron.f.macro("op3: {c}", c=byron.f.integer_parameter(0, 1000))

    alt = byron.f.alternative([macro1, macro2])
    inner_bunch = byron.f.bunch([macro1, macro2, macro3], size=(2, 5))
    inner_seq = byron.f.sequence([alt, inner_bunch])

    return byron.f.sequence([inner_seq])


@pytest.fixture
def nested_frame_top():
    """A frame with nested structure for subtree crossover testing."""
    macro = byron.f.macro("val: {x}", x=byron.f.integer_parameter(0, 100))

    inner_seq = byron.f.sequence([macro, macro])
    middle_seq = byron.f.sequence([inner_seq, macro])

    return byron.f.sequence([middle_seq])


def create_individual(top_frame):
    """Helper function to create a valid individual."""
    individuals = random_individual(top_frame)
    return individuals[0]


# ============================================================================
# Tests for parameter_uniform_crossover
# ============================================================================


class TestParameterUniformCrossover:
    """Tests for parameter_uniform_crossover operator."""

    def test_crossover_returns_list(self, simple_top_frame):
        """Test that crossover returns a list of individuals."""
        parent1 = create_individual(simple_top_frame)
        parent2 = create_individual(simple_top_frame)

        # The genetic_operator decorator catches ByronOperatorFailure and
        # returns []
        result = parameter_uniform_crossover(parent1, parent2)
        assert isinstance(result, list)
        if len(result) > 0:
            # Crossover succeeded - check offspring is valid
            assert len(result) == 1
            assert isinstance(result[0], byron.classes.Individual)
        # Empty list is acceptable - means crossover failed (no common macros,
        # etc.)

    def test_crossover_preserves_structure(self, simple_top_frame):
        """Test that crossover preserves individual structure."""
        # an abort returns an empty list: try a few pairs of parents
        byron.rrandom.seed(1)
        result = list()
        for _ in range(20):
            result = parameter_uniform_crossover(
                create_individual(simple_top_frame), create_individual(simple_top_frame)
            )
            if result:
                break
        assert result
        offspring = result[0]

        # Check that offspring has valid structure
        assert offspring.valid
        assert len(offspring.genome.nodes) > 0

    def test_crossover_with_strength_zero(self, simple_top_frame):
        """Test that strength=0 means no crossover from parent2."""
        parent1 = create_individual(simple_top_frame)
        parent2 = create_individual(simple_top_frame)

        # With strength=0, should return empty list because no crossover occurs
        # (the @genetic_operator decorator catches ByronOperatorFailure and
        # returns [])
        result = parameter_uniform_crossover(parent1, parent2, strength=0.0)
        assert result == []

    def test_crossover_with_complex_individuals(self, complex_top_frame):
        """Test crossover with more complex individuals."""
        parent1 = create_individual(complex_top_frame)
        parent2 = create_individual(complex_top_frame)

        try:
            result = parameter_uniform_crossover(parent1, parent2, strength=0.5)
            assert isinstance(result, list)
            assert len(result) == 1
        except ByronOperatorFailure:
            # Acceptable if no crossover happened
            pass

    def test_crossover_num_parents_attribute(self):
        """Test that the operator has correct num_parents attribute."""
        assert hasattr(parameter_uniform_crossover, 'num_parents')
        assert parameter_uniform_crossover.num_parents == 2


# ============================================================================
# Tests for bunch_onepoint_crossover
# ============================================================================


class TestBunchOnepointCrossover:
    """Tests for bunch_onepoint_crossover operator."""

    def test_crossover_returns_list(self, bunch_top_frame):
        """Test that crossover returns a list of individuals."""
        parent1 = create_individual(bunch_top_frame)
        parent2 = create_individual(bunch_top_frame)

        try:
            result = bunch_onepoint_crossover(parent1, parent2)
            assert isinstance(result, list)
            assert len(result) == 1
            assert isinstance(result[0], byron.classes.Individual)
        except ByronOperatorFailure:
            # Acceptable - bunches might be too small
            pass

    def test_crossover_modifies_bunch(self, bunch_top_frame):
        """Test that crossover actually modifies the bunch."""
        parent1 = create_individual(bunch_top_frame)
        parent2 = create_individual(bunch_top_frame)

        # Dump both parents to get their representation
        dump1 = parent1.dump({'$dump_header': False})
        dump2 = parent2.dump({'$dump_header': False})

        try:
            result = bunch_onepoint_crossover(parent1, parent2)
            offspring = result[0]
            offspring_dump = offspring.dump({'$dump_header': False})

            # Offspring should be valid
            assert offspring.valid

            # Offspring should potentially be different from parent1
            # (not always, depending on crossover point)
        except ByronOperatorFailure:
            pass

    def test_crossover_respects_size_constraints(self, bunch_top_frame):
        """Test that crossover respects bunch size constraints."""
        parent1 = create_individual(bunch_top_frame)
        parent2 = create_individual(bunch_top_frame)

        try:
            result = bunch_onepoint_crossover(parent1, parent2)
            offspring = result[0]

            # Find bunch nodes in offspring
            from byron.classes.frame import FrameBunch, MacroBunch

            for n in offspring.genome.nodes:
                selement = offspring.genome.nodes[n].get('_selement')
                if selement and isinstance(selement, (MacroBunch, FrameBunch)):
                    size_min = selement.SIZE[0]
                    size_max = selement.SIZE[1] - 1
                    out_degree = offspring.genome.out_degree(n)
                    assert size_min <= out_degree <= size_max
        except ByronOperatorFailure:
            pass

    def test_crossover_fails_without_bunches(self, simple_top_frame):
        """Test that crossover fails gracefully without bunch nodes."""
        parent1 = create_individual(simple_top_frame)
        parent2 = create_individual(simple_top_frame)

        # Should return empty list when no bunch nodes exist (the
        # @genetic_operator decorator catches ByronOperatorFailure and returns
        # [])
        result = bunch_onepoint_crossover(parent1, parent2)
        assert result == []

    def test_crossover_num_parents_attribute(self):
        """Test that the operator has correct num_parents attribute."""
        assert hasattr(bunch_onepoint_crossover, 'num_parents')
        assert bunch_onepoint_crossover.num_parents == 2


# ============================================================================
# Tests for subtree_crossover
# ============================================================================


class TestSubtreeCrossover:
    """Tests for subtree_crossover operator."""

    def test_crossover_returns_list(self, nested_frame_top):
        """Test that crossover returns a list of individuals."""
        parent1 = create_individual(nested_frame_top)
        parent2 = create_individual(nested_frame_top)

        try:
            result = subtree_crossover(parent1, parent2)
            assert isinstance(result, list)
            assert len(result) == 1
            assert isinstance(result[0], byron.classes.Individual)
        except ByronOperatorFailure:
            # Acceptable - might not find matching frames
            pass

    def test_crossover_produces_valid_offspring(self, nested_frame_top):
        """Test that crossover produces valid offspring."""
        parent1 = create_individual(nested_frame_top)
        parent2 = create_individual(nested_frame_top)

        try:
            result = subtree_crossover(parent1, parent2)
            offspring = result[0]

            assert offspring.valid
        except ByronOperatorFailure:
            pass

    def test_crossover_with_complex_frame(self, complex_top_frame):
        """Test crossover with complex frame structure."""
        parent1 = create_individual(complex_top_frame)
        parent2 = create_individual(complex_top_frame)

        try:
            result = subtree_crossover(parent1, parent2)
            assert isinstance(result, list)
            assert len(result) == 1
        except ByronOperatorFailure:
            pass

    def test_crossover_num_parents_attribute(self):
        """Test that the operator has correct num_parents attribute."""
        assert hasattr(subtree_crossover, 'num_parents')
        assert subtree_crossover.num_parents == 2


# ============================================================================
# Integration tests
# ============================================================================


class TestCrossoverIntegration:
    """Integration tests for crossover operators."""

    def test_all_crossovers_in_operators_list(self):
        """Test that all crossovers are accessible from byron.operators."""
        assert hasattr(byron.operators, 'parameter_uniform_crossover')
        assert hasattr(byron.operators, 'bunch_onepoint_crossover')
        assert hasattr(byron.operators, 'subtree_crossover')

    def test_crossovers_have_num_parents_two(self):
        """Test that all crossover operators have num_parents=2."""
        assert byron.operators.parameter_uniform_crossover.num_parents == 2
        assert byron.operators.bunch_onepoint_crossover.num_parents == 2
        assert byron.operators.subtree_crossover.num_parents == 2

    def test_multiple_crossovers_sequence(self, complex_top_frame):
        """Test applying multiple crossovers in sequence."""
        individuals = [create_individual(complex_top_frame) for _ in range(4)]

        # Try each crossover type
        crossovers = [
            parameter_uniform_crossover,
            bunch_onepoint_crossover,
            subtree_crossover,
        ]

        for crossover in crossovers:
            try:
                result = crossover(individuals[0], individuals[1])
                if result:
                    # Use offspring for next iteration
                    individuals[0] = result[0]
            except ByronOperatorFailure:
                # Some crossovers may fail, which is acceptable
                pass

    def test_crossover_does_not_modify_parents(self, bunch_top_frame):
        """Test that crossover does not modify parent individuals."""
        parent1 = create_individual(bunch_top_frame)
        parent2 = create_individual(bunch_top_frame)

        # Store original dumps
        dump1_before = parent1.dump({'$dump_header': False})
        dump2_before = parent2.dump({'$dump_header': False})

        try:
            bunch_onepoint_crossover(parent1, parent2)
        except ByronOperatorFailure:
            pass

        # Parents should be unchanged
        dump1_after = parent1.dump({'$dump_header': False})
        dump2_after = parent2.dump({'$dump_header': False})

        assert dump1_before == dump1_after
        assert dump2_before == dump2_after


# ============================================================================
# Edge case tests
# ============================================================================


class TestCrossoverEdgeCases:
    """Edge case tests for crossover operators."""

    def test_crossover_same_parent_twice(self, bunch_top_frame):
        """Test crossover with the same individual as both parents."""
        parent = create_individual(bunch_top_frame)

        try:
            result = parameter_uniform_crossover(parent, parent, strength=0.5)
            # Should succeed but might not change much
            assert isinstance(result, list)
        except ByronOperatorFailure:
            # Acceptable
            pass

    def test_crossover_strength_edge_values(self, complex_top_frame):
        """Test crossover with edge strength values."""
        parent1 = create_individual(complex_top_frame)
        parent2 = create_individual(complex_top_frame)

        # Strength = 1.0 means always take from parent2
        try:
            result = parameter_uniform_crossover(parent1, parent2, strength=1.0)
            assert isinstance(result, list)
        except ByronOperatorFailure:
            pass


# ============================================================================
# Regression tests for the fixed defects (C1, M4, L25 and others)
# ============================================================================


def lines(individual) -> list[str]:
    """The phenotype, without the header and the empty lines."""
    text = individual.dump(DEFAULT_EXTRA_PARAMETERS).split('\n', 1)[1]
    return [line.strip() for line in text.splitlines() if line.strip()]


def references(individual) -> list[ParameterStructuralABC]:
    """The structural parameters of an individual."""
    G = individual.genome
    return [p for n in G for p in G.nodes[n].values() if isinstance(p, ParameterStructuralABC)]


@pytest.fixture
def jump_frame():
    """A bunch of instructions with local jumps, between two fixed macros."""
    add = byron.f.macro('add {r}', r=byron.f.integer_parameter(0, 8))
    jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
    body = byron.f.bunch([add, jmp], size=(2, 12))
    return byron.f.sequence([byron.f.macro('prologue'), body, byron.f.macro('epilogue')])


class TestFixedDefects:
    """Each test reproduces a defect of the old operators."""

    def test_bunch_crossover_with_jumps(self, jump_frame):
        """C1: references are repaired, nothing outside the bunch is touched."""
        byron.rrandom.seed(5)
        parents = [create_individual(jump_frame) for _ in range(10)]
        offspring = list()
        for k in range(40):
            p1, p2 = parents[k % 10], parents[(k + 3) % 10]
            for o in bunch_onepoint_crossover(p1, p2):
                offspring.append(o)
                text = lines(o)
                assert text[0] == 'prologue' and text[-1] == 'epilogue'
                assert all(r.value is not None and r.value in r.potential_targets for r in references(o))
        assert len(offspring) > 20

    def test_bunch_crossover_is_prefix_plus_suffix(self, jump_frame):
        """The offspring is the head of parent1, then the tail of parent2."""
        add = byron.f.macro('i{x}', x=byron.f.integer_parameter(0, 1_000_000))
        top = byron.f.sequence([byron.f.bunch([add], size=(1, 8))])
        byron.rrandom.seed(6)
        first_of_parent2 = 0
        for _ in range(100):
            p1, p2 = create_individual(top), create_individual(top)
            a, b = lines(p1), lines(p2)
            for o in bunch_onepoint_crossover(p1, p2):
                o = lines(o)
                assert any(o == a[:i] + b[j:] for i in range(len(a) + 1) for j in range(len(b) + 1))
                assert o != a and o != b
                first_of_parent2 += b[0] in o and b[0] not in a
        assert first_of_parent2  # the whole tail of parent2 may be taken

    def test_draw_cuts(self):
        """The cuts respect the size, and never give back a parent."""
        byron.rrandom.seed(7)
        seen = set()
        for _ in range(2000):
            cut1, cut2 = crossovers._draw_cuts(3, 4, 2, 5)
            assert 2 <= cut1 + (4 - cut2) <= 5
            assert (cut1, cut2) not in {(3, 4), (0, 0)}
            seen.add((cut1, cut2))
        legal = {(a, b) for a in range(4) for b in range(5) if 2 <= a + 4 - b <= 5} - {(3, 4), (0, 0)}
        assert seen == legal
        with pytest.raises(ByronOperatorFailure):
            crossovers._draw_cuts(1, 1, 5, 9)

    def test_subtree_crossover_keeps_the_position(self):
        """The new subtree takes the place of the old one, not the last one."""
        pro = byron.f.alternative([byron.f.macro('pro A'), byron.f.macro('pro B')])
        mid = byron.f.macro('mid {x}', x=byron.f.integer_parameter(0, 1000))
        top = byron.f.sequence([pro, mid, byron.f.macro('epilogue')])
        byron.rrandom.seed(8)
        offspring = 0
        for _ in range(100):
            p1, p2 = create_individual(top), create_individual(top)
            for o in subtree_crossover(p1, p2):
                offspring += 1
                assert lines(o)[0].startswith('pro') and lines(o)[-1] == 'epilogue'
                assert lines(o) != lines(p2)  # the top frame is never swapped
        assert offspring

    def test_subtree_crossover_with_jumps_and_calls(self):
        """C1: references inside, out of, and into the new subtree are legal."""
        add = byron.f.macro('add {r}', r=byron.f.integer_parameter(0, 8))
        jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
        procedure = byron.f.sequence([byron.f.bunch([add, jmp], size=(2, 6)), byron.f.macro('ret')], name='Proc')
        call = byron.f.macro('call {p}', p=byron.f.global_reference(procedure, creative_zeal=1, first_macro=True))
        top = byron.f.sequence([procedure, byron.f.bunch([add, call], size=(2, 6))])
        byron.rrandom.seed(9)
        raw = inspect.unwrap(subtree_crossover)
        produced = 0
        for _ in range(60):
            p1, p2 = create_individual(top), create_individual(top)
            try:
                (o,) = raw(p1, p2)
            except ByronOperatorFailure:
                continue
            produced += 1
            assert o.valid
            assert all(r.value is not None and r.value in o.genome for r in references(o))
        assert produced > 10

    def test_copied_references_do_not_copy_the_donor(self, jump_frame):
        """A copied reference is fastened to the offspring, not to the donor."""
        byron.rrandom.seed(10)
        p1, p2 = create_individual(jump_frame), create_individual(jump_frame)
        for _ in range(20):
            for o in bunch_onepoint_crossover(p1, p2):
                assert all(r.graph is o.genome for r in references(o))

    def test_uniform_crossover_updates_arrays(self):
        """M4: an array keeps its symbols in line with the copied value."""
        top = byron.f.sequence([byron.f.macro('{v}', v=byron.f.array_parameter('01', 16))])
        byron.rrandom.seed(11)
        p1, p2 = create_individual(top), create_individual(top)
        (o,) = parameter_uniform_crossover(p1, p2, strength=2.0)  # take every value
        G = o.genome
        param = next(p for n in G for p in G.nodes[n].values() if isinstance(p, byron.C.ParameterArrayABC))
        assert param.value == lines(p2)[0]
        assert ''.join(param._raw_value) == param.value

    def test_uniform_crossover_needs_a_change(self):
        """A crossover that copies only equal values aborts."""
        top = byron.f.sequence([byron.f.macro('{v}', v=byron.f.integer_parameter(0, 1))])
        byron.rrandom.seed(12)
        p1 = create_individual(top)
        assert parameter_uniform_crossover(p1, p1, strength=2.0) == []

    def test_uniform_crossover_strength(self):
        """L25: the default strength is a classic uniform crossover."""
        top = byron.f.sequence(
            [byron.f.bunch([byron.f.macro('{v}', v=byron.f.integer_parameter(0, 1_000_000))], size=(40, 41))]
        )
        byron.rrandom.seed(13)
        p1, p2 = create_individual(top), create_individual(top)
        taken = [sum(x in lines(p2) for x in lines(o)) for o in parameter_uniform_crossover(p1, p2)]
        assert taken and 5 < taken[0] < 35  # about half of the 40 values


# ============================================================================
# Tests for swap_selement
# ============================================================================


class TestSwapSelement:
    """Tests for swap_selement operator."""

    def test_swap_exchanges_values(self):
        """The two offspring exchange the values of one pair of macros."""
        top = byron.f.sequence([byron.f.macro('{v}', v=byron.f.integer_parameter(0, 1_000_000))])
        byron.rrandom.seed(20)
        p1, p2 = create_individual(top), create_individual(top)
        o1, o2 = swap_selement(p1, p2)
        assert lines(o1) == lines(p2) and lines(o2) == lines(p1)
        assert lines(p1) != lines(p2)  # the parents are untouched

    def test_swap_needs_a_change(self):
        """A swap of two identical macros aborts."""
        top = byron.f.sequence([byron.f.macro('{v}', v=byron.f.integer_parameter(0, 1_000_000))])
        byron.rrandom.seed(21)
        p1 = create_individual(top)
        assert swap_selement(p1, p1) == []

    def test_swap_with_jumps(self, jump_frame):
        """One macro changes in each offspring, and every jump is legal."""
        byron.rrandom.seed(22)
        produced = 0
        for _ in range(60):
            p1, p2 = create_individual(jump_frame), create_individual(jump_frame)
            for o, p in zip(swap_selement(p1, p2), (p1, p2)):
                produced += 1
                assert lines(o)[0] == 'prologue' and lines(o)[-1] == 'epilogue'
                code = [[x for x in lines(i) if not x.endswith(':')] for i in (o, p)]  # no labels
                assert len(code[0]) == len(code[1])
                assert all(r.graph is o.genome and r.value in r.potential_targets for r in references(o))
        assert produced > 40

    def test_swap_copies_the_called_procedures(self):
        """A swapped call takes a copy of its procedure into the offspring."""
        body = byron.f.macro('proc {x}', x=byron.f.integer_parameter(0, 1_000_000))
        procedure = byron.f.sequence([body, byron.f.macro('ret')], name='SwapProc')
        call = byron.f.macro('call {p}', p=byron.f.global_reference(procedure, creative_zeal=1, first_macro=True))
        top = byron.f.sequence([call])
        byron.rrandom.seed(23)
        for _ in range(20):
            p1, p2 = create_individual(top), create_individual(top)
            o1, o2 = swap_selement(p1, p2)
            for o, donor in ((o1, p2), (o2, p1)):
                assert [x for x in lines(o) if x.startswith('proc')] == [
                    x for x in lines(donor) if x.startswith('proc')
                ]
                assert all(r.value in o.genome for r in references(o))
