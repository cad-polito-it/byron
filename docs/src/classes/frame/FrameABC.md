# FrameABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/frame.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/frame.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

The abstract base class of the frames, the syntactic elements that structure the grammar without producing text (sequences, alternatives, bunches); it derives from [`SElement`](../selement/SElement.md) and [`Paranoid`](../paranoid/Paranoid.md). Two class attributes are set by the framework: `DEPTH_LIMIT` (how many instances may be nested in each other, `None` for no limit, set by [`bnf`](../../framework/bnf/bnf.md) and checked by [`_recursive_unroll`](../../operators/graph_tools/_recursive_unroll.md)) and `BYRON_OPERATOR` (the operator, `|` or `-`, and the id of a frame built by [`combine_elements`](../../framework/framework/combine_elements.md); `None` for the other frames).

## \_\_init\_\_

Calls the parent constructor and creates an empty list of checks.

## \_\_str\_\_

Magic method: the name of the Python class.

## valid

A property: always `True`; a `TODO` in the source.

## successors

An abstract property: the classes of the elements that may follow the frame in the structure tree, defined by the subclasses.

## run\_paranoia\_checks

Delegates to the parent: always `True`.

## shannon

A property: the hash of the class, as a list.
