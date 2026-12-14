# GrammarSignature.__str__

Method of `GrammarSignature`, defined in `/src/byron/framework/signature.py`.

## Overview

Describes a signature by the first 12 hexadecimal digits of its digest, e.g. `Grammar signature 3fa1c2b4d5e6…`.

## Pseudocode

```text
return 'Grammar signature ' + digest[:12] + '…'  # (1)
```

## Steps

1. Return the truncated digest.
