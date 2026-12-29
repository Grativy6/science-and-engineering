/* Boot ROM for one recorded PECAN WebAuthn format. No private key,
 * network, general JSON parser, signature-valid input or action selector.
 * Authentication uses BearSSL 0.6, including SHA-256 and ES256.
 */
#include <stdint.h>
#include <string.h>
#include <bearssl.h>

typedef unsigned char byte;
/* Two separate, frozen read apertures. Offsets are part of the test ABI. */
#define TRUST ((const byte *)0x20000u)
#define MAIL  ((const byte *)0x30000u)
#define WORD(BASE,OFFSET) (*(const uint32_t *)((BASE)+(OFFSET)))
enum { OK=0xa501, COMMAND=1, SHAPE=2, CONTEXT=3, RP=4, FLAGS=5, SIGNATURE=6, CONFIG=7 };
static void hash(const void *s, size_t n, byte out[32]){
    br_sha256_context h;
    br_sha256_init(&h);
    br_sha256_update(&h,s,n);
    br_sha256_out(&h,out);
}
static char *put(char *p,const char *s){
    while(*s)*p++=*s++;
    return p;
}
static char *ref(char *p,const byte *q){
    const char *x="0123456789abcdef";
    p=put(p,"sha256:");
    for(unsigned i=0;i<32;i++){
        *p++=x[q[i]>>4]; *p++=x[q[i]&15];
    }
    return p;
}
static char *url64(char *p,const byte *q,unsigned n){
    const char *x="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
    unsigned v=0,bits=0;
    while(n--){
        v=(v<<8)|*q++; bits+=8;
        while(bits>=6){bits-=6; *p++=x[(v>>bits)&63];}
    }
    if(bits)*p++=x[(v<<(6-bits))&63];
    return p;
}
static char *decimal(char *p,uint32_t n){
    char tmp[10]; unsigned i=0;
    do{tmp[i++]='0'+n%10; n/=10;}while(n);
    do{*p++=tmp[--i];}while(i);
    return p;
}
static char *origin(char *p){
    return decimal(put(p,"http://localhost:"),WORD(TRUST,308));
}
static void challenge(byte out[32]){
    /* Sorted ASCII keys for this scalar-only application profile. Fixed
     * constants and typed binary fields only. No relayed JSON here.
     * Maximum 795 bytes, including a five-digit port and two ten-digit times.
     */
    const byte *t=TRUST;
    char body[832]; char *p=body;
    uint32_t issued=WORD(t,304);
    p=ref(put(p,"{\"account\":\""),t+64);
    p=put(p,"\",\"action\":\"PECAN.reopen-one-review.v1\",\"aperture\":\"amber-lamp-v1\"");
    p=url64(put(p,",\"credential\":\""),t+192,32);
    p=put(p,"\",\"endpoint\":\"house/desk/amber\",\"execution\":\"NONE\",\"expires\":");
    p=decimal(p,issued+120);
    p=url64(put(p,",\"instance\":\""),t+288,16);
    p=decimal(put(p,"\",\"issued\":"),issued);
    p=put(p,",\"model\":\"504543414e2d454d4245522d31e13124\",\"nonce\":\"");
    p=url64(p,t+224,32);
    p=origin(put(p,"\",\"origin\":\""));
    p=url64(put(p,"\",\"owner\":\""),t+256,32);
    p=ref(put(p,"\",\"refusal\":\""),t+96);
    p=decimal(put(p,"\",\"rp\":\"localhost\",\"slot\":"),WORD(t,312));
    p=ref(put(p,",\"subject\":\""),t+128);
    p=ref(put(p,"\",\"tip\":\""),t+160);
    p=put(p,"\"}");
    hash(body,p-body,out);
}
static int match_client(const byte *raw,unsigned len){
    char client[160];byte digest[32];
    challenge(digest);
    char *p=put(client,"{\"type\":\"webauthn.get\",\"challenge\":\"");
    p=url64(p,digest,32);
    p=origin(put(p,"\",\"origin\":\""));
    p=put(p,"\",\"crossOrigin\":false}");
    return (unsigned)(p-client)==len && memcmp(client,raw,len)==0;
}
unsigned verify(void){
    const byte *t=TRUST,*m=MAIL,*client=m+16,*auth=m+176,*sig=m+216;
    unsigned cl=WORD(m,4),al=WORD(m,8),sl=WORD(m,12);
    if(WORD(m,0)!=1)return COMMAND;
    if(cl>160 || al!=37 || sl<8 || sl>72)return SHAPE;
    if(WORD(t,304)>UINT32_MAX-120 || !WORD(t,308) || WORD(t,308)>65535 ||
       !WORD(t,312))return CONFIG;
    if(!match_client(client,cl))return CONTEXT;
    byte h[32],signed_data[69],point[65];
    hash("localhost",9,h);
    if(memcmp(auth,h,32))return RP;
    /* Only UP + UV. No extensions, additional flags or backup state. */
    if(auth[32]!=5)return FLAGS;
    memcpy(signed_data,auth,37);
    hash(client,cl,signed_data+37);
    hash(signed_data,sizeof signed_data,h);
    point[0]=4;memcpy(point+1,t,64);
    br_ec_public_key key={BR_EC_secp256r1,point,sizeof point};
    if(!br_ecdsa_i31_vrfy_asn1(&br_ec_p256_m31,h,sizeof h,&key,sig,sl))
        return SIGNATURE;
    return OK;
}
