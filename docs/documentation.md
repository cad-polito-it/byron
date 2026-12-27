# Documentation

How Byron works, explained by topic. These guides are meant to be read; to look up a specific class, function or file, go to the [source notes](source).

## Guides

* [Evolution](evolution): a primer on natural and artificial evolution, and how Byron evolves programs.
* [Terminology](terminology): the terms used in the code, the documentation and the examples.
* [Data structures](data): how a grammar becomes a set of classes, and how an individual stores its genome as a typed directed multigraph.
* [References and Links](references): how one part of a program refers to another, the `LINK` edges that store the references, and what the dump writes for them.
* [Initializers](book/initializers): how an individual is generated from the grammar, with an explanation of the code.
* [Mutations](book/mutations): what each mutation does, shown with parent and offspring as text, forest and linear genetic program.
* [Crossovers](book/crossovers): what each crossover does, and its variants.
* [Paranoia](paranoia): the consistency checks that run unless Python is started with `-O`.

If you are new to Byron, read them in this order: evolution and terminology give the background, and the operators change the structures that data and references describe.

## Reference pages

* [Operators](operators): when each genetic operator aborts, and which arguments it ignores.
* [A notation for frames](notation): writing a grammar with Python lists, sets and operators.
* [Checkpoints](checkpointing): how a run is saved and resumed.
* [Problems](problems): how to save the individuals whose evaluation fails, or is suspicious.
* [Profiles](profiles): presets for logging, hints and notebook output.
