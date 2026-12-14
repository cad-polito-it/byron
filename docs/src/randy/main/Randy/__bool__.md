# Randy.__bool__

Method of `Randy`, defined in `/src/byron/randy/main.py`.

## Overview

Makes the truth value of the generator a fair coin toss: `if rrandom:` is true half of the time, and consumes a random number. As a consequence, `if rrandom` cannot be used to test whether the object exists.

## Pseudocode

```text
return self.boolean()  # (1)
```

## Steps

1. Return a random boolean with probability 0.5.
