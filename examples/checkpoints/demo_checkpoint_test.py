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

from pathlib import Path

import byron
from byron.tools.checkpoint import load_population

CHECKPOINT = Path('demo_checkpoint.pkl')
NUM_BITS = 30


@byron.fitness_function
def fitness(phenotype: str) -> int:
    return phenotype.count('1')


def run_session(session_num):
    # Check starting point
    if CHECKPOINT.exists():
        old_pop = load_population(CHECKPOINT)
        starting_gen = old_pop.generation
        print(f"\n📂 Session {session_num}: Continuing from generation {starting_gen}")
        print(f"   Previous best: {old_pop[0].fitness}")
    else:
        starting_gen = 0
        print(f"\n🆕 Session {session_num}: Starting fresh")

    # Run evolution
    macro = byron.f.macro('{v}', v=byron.f.array_parameter('01', NUM_BITS))
    top_frame = byron.f.sequence([macro])
    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)

    pop = byron.ea.simple_ea(
        top_frame,
        evaluator,
        mu=10,
        lambda_=20,
        max_generation=5,
        checkpoint_file=CHECKPOINT,
        checkpoint_every=5,
        target_fitness=byron.fitness.make_fitness(NUM_BITS),
    )

    actual_gen = starting_gen + pop.generation
    print(f"✓ Session {session_num} complete: now at generation {actual_gen}, best = {pop[0].fitness}")
    return actual_gen


# Run 3 consecutive sessions
print("=" * 60)
print("MULTI-SESSION EVOLUTION DEMO")
print("=" * 60)

gen1 = run_session(1)
gen2 = run_session(2)
gen3 = run_session(3)

print("\n" + "=" * 60)
print("FINAL RESULTS")
print("=" * 60)
print(f"Session 1: 0 → {gen1}")
print(f"Session 2: {gen1} → {gen2}")
print(f"Session 3: {gen2} → {gen3}")
print(f"\n✓ Total: {gen3} generations across 3 sessions!")
