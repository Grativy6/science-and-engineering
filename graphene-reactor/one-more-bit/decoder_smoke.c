#include "lamp_decoder.h"
#include <stdio.h>
#include <inttypes.h>
int main(void) {
    uint32_t i, j;
    int expected;
    unsigned long n = 0;
    while (scanf("%" SCNu32 " %" SCNu32 " %d", &i, &j, &expected)==3) {
        if ((int)forge_shape(i,j) != expected) return 1;
        ++n;
    }
    if (!feof(stdin) || n == 0) return 2;
    printf("C decoder passed %lu vectors.\n",n);
    return 0;
}
