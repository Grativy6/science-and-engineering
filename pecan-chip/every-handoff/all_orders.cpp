// Independent GF(32) checker. Feed it two 25-symbol transmissions as integers.
// Consecutive masks in reflected Gray order change exactly one chosen input.
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdint>
using U=uint64_t;
using Word=std::array<int,25>;
int mul(int a,int b){
    int z=0;
    for(int i=0;i<5;i++) if((a>>i)&1)z^=b<<i;
    for(int i=8;i>=5;--i) if((z>>i)&1)z^=0x25<<(i-5);
    return z;
}
// Coefficients of product (X+2^i) for i=0..12. No interpolation table.
std::array<int,14> coeff(){
    std::array<int,14> c{};c[0]=1;
    int point=1;
    for(int i=0;i<13;i++){
        for(int j=i+1;j>=0;--j)c[j]=mul(point,c[j])^(j==0?0:c[j-1]);
        point=mul(point,2);
    }
    return c;
}
U check(Word w){
    static const auto c=coeff();
    U r=w[0]>>4;
    unsigned p=0;
    for(int i=0;i<13;++i)p^=w[i];
    r=2*r+__builtin_parity(p);
    for(int i=0;i<12;++i){
        int v=0;
        for(int j=0;j<14;++j)v^=mul(w[i+j],c[j]);
        r=(r<<5)|v;
    }
    return r;
}
int main(){
    Word a,b;
    for(auto w:{&a,&b})for(int& v:*w)
        if(scanf("%d",&v)!=1||v<0||v>31)return 2;
    if(a==b||check(a)||check(b))return 3;
    unsigned diff=0;
    U delta[25];
    for(unsigned i=0;i<25;++i){
        if(a[i]!=b[i])diff|=1u<<i;
        Word w{};w[i]=a[i]^b[i];delta[i]=check(w);
    }
    U bins[25][4]={};
    unsigned which=0;
    U residue=0;
    for(unsigned i=0;i<(1u<<25);++i){
        if(i){
            int j=__builtin_ctz(i);
            which^=1u<<j;
            residue^=delta[j];
        }
        int changes=__builtin_popcount((which^(which>>1))&0xffffffu);
        int result=residue ? 2 : !(which&diff) ? 0 : (which&diff)==diff ? 1 : 3;
        ++bins[changes][result];
    }
    for(int i=0;i<25;++i){
        printf("%d",i);
        for(auto n:bins[i])printf(" %llu",(unsigned long long)n);
        puts("");
        if(bins[i][3])return 4;
    }
}
