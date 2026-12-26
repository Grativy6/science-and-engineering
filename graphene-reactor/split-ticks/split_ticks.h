/* Known synthetic M/E model, bounded hidden clock. No device I/O.
   Use the calibrated inputs described in split-ticks.md. */
#ifndef GRAPHENE_SPLIT_TICKS_H
#define GRAPHENE_SPLIT_TICKS_H
#include <stdint.h>

enum split_shape { SPLIT_INVALID=-1, SPLIT_E=0, SPLIT_M=1 };

/* Call at tick one. UINT32_MAX indicates an invalid first code. */
static inline uint32_t split_threshold(uint32_t i) {
    if (i >= 4194304u) return UINT32_MAX;
    if (i < 1153926u) return 0u;
    if (i < 1500041u) return i + ((i + 1u) >> 1) + 3701521u;
    if (i < 1947357u) return i + 4451542u;
    return 6398899u;
}

/* Call with the threshold returned above for the same pulse. */
static inline enum split_shape split_decide(uint32_t threshold, uint32_t j) {
    if (threshold > 6398899u || j >= 8388608u) return SPLIT_INVALID;
    return j >= threshold ? SPLIT_M : SPLIT_E;
}

/* Optional narrow interface: 20 bits between samples. The C type itself
   remains 32 bits. All ones is reserved for invalid or uninitialized. */
static inline uint32_t split_hold(uint32_t i) {
    if (i >= 4194304u) return 1048575u;
    if (i < 1153926u) return 0u;
    if (i >= 1947357u) return 793432u;
    return i - 1153925u;
}

static inline uint32_t split_restore(uint32_t state) {
    if (state > 793432u) return UINT32_MAX;
    return split_threshold(state + 1153925u);
}
#endif
