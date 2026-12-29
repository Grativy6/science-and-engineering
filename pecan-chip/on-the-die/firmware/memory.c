#include "string.h"
typedef unsigned char octet;
void *memcpy(void *out,const void *in,size_t n){
    octet *p=out;const octet *q=in;
    for(size_t i=0;i<n;i++)p[i]=q[i];
    return out;
}
void *memmove(void *out,const void *in,size_t n){
    octet *p=out;const octet *q=in;
    if(p>q){while(n){--n;p[n]=q[n];}return out;}
    return memcpy(out,in,n);
}
void *memset(void *out,int c,size_t n){
    octet *p=out;while(n--)*p++=(octet)c;return out;
}
int memcmp(const void *a,const void *b,size_t n){
    const octet *x=a,*y=b;
    for(size_t i=0;i<n;i++)if(x[i]!=y[i])return (int)x[i]-(int)y[i];
    return 0;
}
size_t strlen(const char *s){size_t n=0;while(s[n])n++;return n;}
