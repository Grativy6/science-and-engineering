/* Graphene Forge: two independent table-free 22+23 decoders.
   Hold the return of ONE encoder; use only its corresponding finish routine.
   State 31 indicates an invalid first input. All states fit in five bits.
   The C carrier is uint8_t. The proof only covers the specified pulse model. */
#ifndef FORGE_ARITHMETIC_TICKS_H
#define FORGE_ARITHMETIC_TICKS_H
#include <stdint.h>

enum at_label { AT_INVALID = -1, AT_E = 0, AT_M = 1 };
enum { AT_BAD_STATE = 31 };

#define AT_LEFT_I  UINT32_C(1153926)
#define AT_LEFT_J  UINT32_C(5432410)
#define AT_RIGHT_I UINT32_C(1946880)
#define AT_RIGHT_J UINT32_C(6398900)
#define AT_STEP    UINT32_C(1536)

/* 21 states. Only a counter and an offset are needed to walk each end. */
static inline uint32_t at_times55(uint32_t x) {
    return (x << 6) - (x << 3) - x;
}

static inline uint32_t at_left_next(uint32_t d) {
    uint32_t t = (d << 5) - (d << 1) - d; /* 29 d */
    return d < 50u ? (t + 26u) >> 4 : (t >> 3) - 74u;
}

static inline uint32_t at_right_next(uint32_t g) {
    return (at_times55(g) >> 4) + AT_STEP;
}

static inline uint8_t at21_hold(uint32_t i) {
    if (i >= (UINT32_C(1) << 22)) return AT_BAD_STATE;
    if (i < AT_LEFT_I) return 0;
    uint32_t g=0;
    for (unsigned k=0;k<=5;++k) {
        if (i >= AT_RIGHT_I-g) return (uint8_t)(20u-k);
        if (k<5) g=at_right_next(g);
    }
    uint32_t d=0;
    for (unsigned k=1;k<=13;++k) {
        d=at_left_next(d);
        if (i < AT_LEFT_I+d) return (uint8_t)k;
    }
    return 14;
}

static inline uint32_t at21_cut(uint32_t state) {
    if (state>20u) return UINT32_MAX;
    if (state==0u) return 0;
    uint32_t x=0;
    if (state<=14u) {
        for (unsigned k=1;k<state;++k) x=at_left_next(x);
        return AT_LEFT_J+((at_times55(x)+31u)>>5);
    }
    for (unsigned k=state;k<20u;++k) x=at_right_next(x);
    return AT_RIGHT_J-x;
}

static inline enum at_label at21_finish(uint32_t state, uint32_t j) {
    if (state>20u || j>=(UINT32_C(1)<<23)) return AT_INVALID;
    return j>=at21_cut(state) ? AT_M : AT_E;
}

/* 31 states. Binary leading-position logic on a nonzero integer. */
static inline unsigned at_msb(uint32_t x) {
    unsigned k=0;
    if (x>>16) {x>>=16; k+=16;}
    if (x>>8)  {x>>=8;  k+=8;}
    if (x>>4)  {x>>=4;  k+=4;}
    if (x>>2)  {x>>=2;  k+=2;}
    return k+(x>>1);
}

static inline uint8_t at31_hold(uint32_t i) {
    if (i >= (UINT32_C(1) << 22)) return AT_BAD_STATE;
    if (i < AT_LEFT_I) return 0;
    if (i >= AT_RIGHT_I) return 30;
    if (i >= AT_RIGHT_I-((AT_STEP<<7)-AT_STEP)) {
        uint32_t x=AT_RIGHT_I-i+AT_STEP;
        unsigned k=at_msb(x)-10u;
        if (x>(AT_STEP<<k)) ++k;
        return (uint8_t)(30u-k);
    }
    uint32_t n=i-AT_LEFT_I+1u;
    unsigned k=at_msb(n);
    if (k<3u) return (uint8_t)(k+1u);
    if (k<6u) return (uint8_t)((k<<1)-2u+((n>>(k-1u))&1u));
    return (uint8_t)((k<18u ? k : 18u)+4u);
}

static inline uint32_t at31_cut(uint32_t state) {
    if (state>=31u) return UINT32_MAX;
    if (!state) return 0;
    if (state<=3u) return AT_LEFT_J+(UINT32_C(1)<<state)-2u;
    if (state>=23u) return AT_RIGHT_J+AT_STEP-(AT_STEP<<(30u-state));
    uint32_t n;
    if (state<=9u) {
        n=UINT32_C(1)<<((state>>1)+1u);
        if (state&1u) n+=n>>1;
    } else {
        n=UINT32_C(1)<<(state-4u);
    }
    return AT_LEFT_J+n+(n>>1);
}

static inline enum at_label at31_finish(uint32_t state, uint32_t j) {
    if (state>=31u || j>=(UINT32_C(1)<<23)) return AT_INVALID;
    return j>=at31_cut(state) ? AT_M : AT_E;
}

#undef AT_LEFT_I
#undef AT_LEFT_J
#undef AT_RIGHT_I
#undef AT_RIGHT_J
#undef AT_STEP
#endif
