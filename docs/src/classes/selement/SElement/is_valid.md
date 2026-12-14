# SElement.is_valid

Method of `SElement`, defined in `/src/byron/classes/selement.py`.

## Overview

Runs all the node checks of the element's class on a node, and tells whether they all pass. The argument is normally a `NodeView`, despite the annotation; an element whose class has no checks is valid with any argument, even `None`.

## Pseudocode

```text
return all(f(node) for f in class.NODE_CHECKS)  # (1)
```

## Steps

1. Call each check in order and stop at the first failure, returning `False`; return `True` if all pass.
