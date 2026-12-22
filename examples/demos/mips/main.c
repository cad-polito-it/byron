// This file is part of Byron v0.8 <https://pypi.org/project/byron/>
// Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
// SPDX-License-Identifier: Apache-2.0

#include <stdio.h>

unsigned long int onemax(void);

int main(void)
{
    unsigned long int result = onemax();

    int fitness = 0;
    for(unsigned long int b=1; b; b <<= 1)
        fitness += !!(result & b);
    printf("%d\n", fitness);

    return 0;
}
