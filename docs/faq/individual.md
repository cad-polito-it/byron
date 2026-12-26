# FAQ: Individuals

## What is the fingerprint of an individual, and where is it used?

The fingerprint is a description of **what the genome holds, regardless of the ids of its nodes**. It is the read-only property [`Individual.fingerprint`](../src/classes/individual/Individual.md#fingerprint), a tuple with one item per node, in preorder of the trees hanging from node zero. Each item records:

- the class of the element of the node, i.e., its frame or macro;
- the form the node takes, if it is an alternative of macros;
- its number of children;
- its parameters, sorted by key: a plain value by its `repr`, a reference by the position of its target in the preorder.

The numbers assigned when the phenotype is written, e.g., those of a `counter_parameter()`, are left out, as they tell nothing about the program.

Two individuals with the same fingerprint encode the same program. For example, a clone has new node ids but the same fingerprint as the original. The opposite does not hold: two individuals with different fingerprints may still produce the same text.

The fingerprint is not what `==` compares: `==` also takes the fitness into account, and matches the two genomes as graphs.

### Where is it used?

1. **Dropping no-op offspring.** The [`@genetic_operator`](../src/registry/genetic_operator.md) wrapper discards every offspring with the same fingerprint as one of its parents: the operator changed nothing. If no offspring is left, the call counts as an abort (see [Genetic Operators](../operators.md)).
2. **Paranoia checks.** When an individual is finalized, Byron stores the hash of its fingerprint. Later checks, e.g., when its fitness is set, compare it with the current one, and fail if the genotype has changed in the meantime. Under `python -O` the hash is not stored and nothing is checked (see [Paranoia](../paranoia.md)).
