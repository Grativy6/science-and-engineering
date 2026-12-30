/* Runs before the key is asked. The same ROM and protected words also
 * build the challenge expected during signature verification. */
#define verify check_assertion
#include "verify.c"
#undef verify

#define PANEL (*(volatile uint32_t *)0x40004u)
#define KEY_HASH (*(volatile uint32_t *)0x40008u)
#define WAIT_KEY (*(volatile uint32_t *)0x4000cu)

static void hex_line(char *p,const byte *raw){
    const char *hex="0123456789ABCDEF";
    for(unsigned i=0;i<16;i++){
        *p++=hex[raw[i]>>4]; *p++=hex[raw[i]&15];
    }
}
static char *two(char *p,unsigned n){
    *p++='0'+n/10;*p++='0'+n%10;return p;
}
unsigned verify(void){
    const byte *t=TRUST;
    const uint32_t issued=WORD(t,304),port=WORD(t,308),turn=WORD(t,312);
    if(issued>UINT32_MAX-120 || !port || port>65535 || !turn)return CONFIG;
    byte hash_of_statement[32];
    char card[16][32];
    memset(card,' ',sizeof card);
    put(card[0],"PECAN / OWNER     EMBER E1.31.24");
    put(card[1],"504543414E2D454D4245522D31E13124");
    put(card[2],"ALLOW ONE REVIEW");
    put(card[4],"       DESK / AMBER LAMP");
    put(card[5],"      NO BLINK / NO SPEND");
    decimal(put(card[6],"TURN "),turn);
    char *p=put(card[7],"UNTIL ");
    unsigned s=(issued+120)%86400;
    p=two(p,s/3600);*p++=':';p=two(p,(s/60)%60);*p++=':';
    put(two(p,s%60)," UTC");
    put(card[8],"REFUSAL / SHA-256");
    hex_line(card[9],t+96);hex_line(card[10],t+112);
    put(card[11],"ACCOUNT / SHA-256");
    hex_line(card[12],t+64);hex_line(card[13],t+80);
    decimal(put(card[14],"LOCALHOST / PORT "),port);
    put(card[15],"  CHECK / PRESS OK / THEN TAP");
    challenge(hash_of_statement);
    for(unsigned y=0;y<16;y++)for(unsigned x=0;x<32;x++)PANEL=(byte)card[y][x];
    for(unsigned j=0;j<32;j++) KEY_HASH=hash_of_statement[j];
    /* This store holds the core until the panel has latched the exact card,
     * a local approval released the challenge and the key response arrived. */
    WAIT_KEY=1;
    __asm__ volatile ("" ::: "memory");
    return check_assertion();
}
