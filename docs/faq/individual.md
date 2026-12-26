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

## What is DeltaEntropy?

The DeltaEntropy (Δ𝐻) of an individual is **how much it contributes to the diversity of its population**. It is the [entropy of the population](../src/classes/population/Population.md#entropy) minus the entropy the population would have without that individual, in bits:

- **positive**: the individual adds diversity, as it holds symbols that are rare or absent in the others;
- **close to zero**: removing the individual would hardly change the diversity;
- **negative**: the individual reduces the diversity, as it repeats symbols that are already common. For example, in a population of many clones and one different individual, the clones have a negative Δ𝐻, and the different one a positive Δ𝐻.

The property [`Population.delta_entropies`](../src/classes/population/Population.md#delta_entropies) lists the values in the order of the individuals:

```python
for individual, delta in zip(population.individuals, population.delta_entropies):
    print(f"{individual}: {delta:+.4f}")
```

Δ𝐻 is not a property of the individual alone: it depends on all the others, so the same individual has different values in different populations. It is not stored, but calculated from the current population each time the property is read. It says nothing about the fitness, and [`simple_ea`](../src/ea/simple_ea/simple_ea.md) does not use it to select or discard individuals: it only shows that of the best one in its log, e.g., `🍀 𝐢87 ⚝3 ┈ 70Ƒ ┈ Δ𝐻 +0.0123`.
