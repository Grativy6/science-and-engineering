/* Two post-noise 23-bit fractions. Only for the specified synthetic sensor.
   Codes outside the interface width are invalid. In-range inputs are assumed
   to come from one of the two allowed shapes. No timestamp input. */
#ifndef FORGE_LAMP_DECODER_H
#define FORGE_LAMP_DECODER_H
#include <stdint.h>

enum forge_pulse { FORGE_INVALID = -1, FORGE_ENDS = 0, FORGE_MIDDLE = 1 };

static inline enum forge_pulse forge_shape(uint32_t i, uint32_t j) {
    if ((i | j) >= (1uL << 23)) return FORGE_INVALID;
    return (j >= 6398899u ||
            2u*j >= i + 8903084u ||
            81u*j >= 70u*i + 278475584u) ? FORGE_MIDDLE : FORGE_ENDS;
}
#endif
