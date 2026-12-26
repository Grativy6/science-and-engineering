/* Graphene Forge. Valid only for the two Split Ticks pulse families.
   Consume 22-bit I, retain state 0..20, then feed 23-bit J from that pulse.
   Codes outside the model but within width may get arbitrary labels.
   The state fits in five bits. The uint8_t below is not a packed type. */
#ifndef FORGE_REACHABLE_H
#define FORGE_REACHABLE_H
#include <stdint.h>

enum reach_label { REACH_INVALID=-1, REACH_E=0, REACH_M=1 };
enum { REACH_BAD_STATE=31 };

/* The first state begins at 0 and accepts every J. Omit those two zeros. */
static const uint32_t reach_start[20] = {
    1153926u, 1153927u, 1153929u, 1153933u, 1153940u,
    1153953u, 1153976u, 1154035u, 1154252u, 1155047u,
    1157964u, 1168665u, 1207918u, 1351911u, 1715477u,
    1882428u, 1929321u, 1942493u, 1946192u, 1947231u
};
static const uint32_t reach_cut[20] = {
    5432410u, 5432412u, 5432416u, 5432423u, 5432435u,
    5432457u, 5432497u, 5432599u, 5432974u, 5434348u,
    5439390u, 5457885u, 5525730u, 5774608u, 6173548u,
    6336170u, 6381847u, 6394677u, 6398280u, 6398901u
};

static inline uint8_t reach_hold(uint32_t i) {
    if (i >= 4194304u) return REACH_BAD_STATE;
    unsigned left=0, right=20;
    while (left<right) {
        unsigned mid = left + (right-left)/2;
        if (i>=reach_start[mid]) left=mid+1;
        else right=mid;
    }
    return (uint8_t)left;
}

static inline enum reach_label reach_finish(uint32_t state,uint32_t j) {
    if (state>20u || j>=8388608u) return REACH_INVALID;
    if (state==0u) return REACH_M;
    return j>=reach_cut[state-1u] ? REACH_M : REACH_E;
}
#endif
