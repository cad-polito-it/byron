# FAQ: Individuals

## What is the fingerprint of an individual, and where is it used?

The fingerprint is a description of **what the genome holds, regardless of the ids of its nodes**. It is the read-only property [`Individual.fingerprint`](../src/classes/individual/Individual.md#fingerprint), a tuple with one item per node, in preorder of the trees hanging from node zero. Each item records:

- the class of the element of the node, i.e., its frame or macro;
- the form the node takes, if it is an alternative of macros;
- its number of children;
- its parameters, sorted by key: a plain value by its `repr`, a reference by the position of its target in the preorder.

The numbers assigned when the phenotype is written, e.g., those of a `counter_parameter()`, are left out, as they tell nothing about the program.

Two individuals with the same fingerprint encode the same program. For example, a clone has new node ids but the same fingerprint as the original. The opposite does not hold: two individuals with different fingerprints may still produce the same text.

The fingerprint is what `==` compares: two individuals are equal if they have the same genotype, whatever their ids, ages and lineages. To check whether two names refer to the very same individual, use `is`.

### Where is it used?

1. **Dropping no-op offspring.** The [`@genetic_operator`](../src/registry/genetic_operator.md) wrapper discards every offspring with the same fingerprint as one of its parents: the operator changed nothing. If no offspring is left, the call counts as an abort (see [Genetic Operators](../operators.md)).
2. **Paranoia checks.** When an individual is finalized, Byron stores its fingerprint. Later checks, e.g., when its fitness is set, compare it with that of the current genome, and fail if the genotype has changed in the meantime. Under `python -O` nothing is checked (see [Paranoia](../paranoia.md)).
3. **Equality and hashing.** `==`, `in` and the sets of individuals use the fingerprint, so a set keeps one individual per genotype; only finalized individuals can be put in a set. The fitness is not compared: two equal individuals may have different fitnesses, e.g., with a noisy fitness function. A [`Population`](../src/classes/population/Population.md) does not rely on `==`, and may hold several individuals with the same genotype.
4. **Entropy.** The symbols of an individual come from the fingerprints of its nodes, with and without their positions (see [`Individual.symbols`](../src/classes/individual/Individual.md#symbols)). The [entropy of the population](../src/classes/population/Population.md#entropy), the 𝐻 in the logs, measures how diverse they are.
