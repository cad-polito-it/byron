// This file is part of Byron v0.8 <https://pypi.org/project/byron/>
// Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
// SPDX-License-Identifier: Apache-2.0

#include <stdio.h>

#define TEMP_SIZE 7
#define SAVED_SIZE 12


extern void asm_call(unsigned long*, unsigned long*);

int main(){
    unsigned long temp[TEMP_SIZE];
    unsigned long saved[SAVED_SIZE];

    asm_call(saved, temp);

    unsigned long result = temp[0];
    int fitness = 0;
    for(unsigned long int b=1; b; b <<= 1)
        fitness += !!(result & b);

    printf("%d\n", fitness);
    return 0;
}