/* Separate translation units keep the decoder independent of test arrays. */
#include <stdint.h>
#if METHOD == 0
#include "../between-ticks/reachable.h"
uint8_t save_input(uint32_t i) {return reach_hold(i);}
int classify(uint32_t s,uint32_t j) {return reach_finish(s,j);}
#elif METHOD == 21
#include "arithmetic_ticks.h"
uint8_t save_input(uint32_t i) {return at21_hold(i);}
int classify(uint32_t s,uint32_t j) {return at21_finish(s,j);}
#elif METHOD == 31
#include "arithmetic_ticks.h"
uint8_t save_input(uint32_t i) {return at31_hold(i);}
int classify(uint32_t s,uint32_t j) {return at31_finish(s,j);}
#else
#error Choose 0, 21, or 31
#endif
