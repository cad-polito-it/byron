# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron

reg8 = byron.g.choice_parameter(['ah', 'bh', 'ch', 'dh', 'al', 'bl', 'cl', 'dl'])
reg16 = byron.g.choice_parameter(['ax', 'bx', 'cx', 'dx'])
int8 = byron.g.integer_parameter(0, 2**8)
int16 = byron.g.integer_parameter(0, 2**16)

opcodes2 = byron.g.choice_parameter(['mov', 'add', 'sub', 'or', 'and'])
opcodes1 = byron.g.choice_parameter(['not', 'neg', 'inc', 'dec'])
opcodes0 = byron.g.choice_parameter(['nop', 'hlt'])

inst8rr = byron.g.macro("{op} {r1}, {r2}", op=opcodes2, r1=reg8, r2=reg8)
inst8ri = byron.g.macro("{op} {r}, {i:#x}", op=opcodes2, r=reg8, i=int8)
inst8r = byron.g.macro("{op} {r}", op=opcodes1, r=reg8)
inst16rr = byron.g.macro("{op} {r1}, {r2}", op=opcodes2, r1=reg16, r2=reg16)
inst16ri = byron.g.macro("{op} {r}, {i:#x}", op=opcodes2, r=reg16, i=int16)
inst16r = byron.g.macro("{op} {r}", op=opcodes1, r=reg16)

tests = byron.g.choice_parameter(['jz', 'jnz', 'jc', 'jnc', 'jo', 'jno', 'js', 'jns'])
branch = byron.g.macro("{test} {label}", test=tests, label=byron.g.local_reference())

main_prologue = "section .text\nglobal _start\n_start:"
init = byron.g.macro("mov ax, {v:#x}\nmov bx, {v:#x}\nmov cx, {v:#x}\nmov dx, {v:#x}", v=int16)

sub_entry = byron.g.macro("\nproc {_node} near", _label='')
sub_exit = byron.g.macro("ret")
sub_body = byron.g.bunch([inst16rr, inst16ri, inst16r, inst8rr, inst8ri, inst8r], (2, 10))
sub = byron.g.sequence([sub_entry, sub_body, sub_exit])

call = byron.g.macro("call {proc}", proc=byron.g.global_reference(sub, first_macro=True, creative_zeal=1))

main_body = byron.g.bunch([inst16rr, inst16ri, inst16r, inst8rr, inst8ri, inst8r, branch, call], size=(5, 20))
full_prog = byron.g.sequence([main_prologue, init, main_body])


@byron.fitness_function
def fitness(phenotype):
    # print(phenotype)
    return phenotype.count('proc'), len(phenotype)
    # raise Exception("Not implemented")


evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)
population = byron.ea.vanilla_ea(full_prog, evaluator, max_generation=1_000, lambda_=20, mu=30)

print(population[0].phenotype)
