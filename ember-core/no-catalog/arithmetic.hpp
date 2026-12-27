// Constant workspace, no history dictionary. Units of stock are whole peaches.
// This header has no dependency on the test generator or the previous catalog.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <stdexcept>
#include <utility>
#include <tuple>
namespace peach {
using U=std::uint64_t;
using Seq=std::array<unsigned char,12>;
constexpr int HOLD=65535;
inline void need(bool x,const char* s){if(!x)throw std::invalid_argument(s);}
inline int mod(int x,int k){int z=x%k;return z>=0?z:z+k;}
inline int divup(int x,int k){return (x+k-1)/k;}
inline int pop(int mask){int cnt=0;while(mask){cnt+=mask&1;mask>>=1;}return cnt;}
inline bool has(int mask,int k){return mask&(1<<(k-1));}
inline int tray(int n,int k){return divup(n,k);}
inline int bill(int n,int t){return divup(150*n+40*t+125*divup(t,2),1000);}
inline int raw(int n,int k,int job){
    int t=tray(n,k),s=k*t-n,c=divup(t,2);
    if(job==0)return k;
    if(job==1)return (t<<8)|s;
    if(job==2)return t;
    if(job==3)return s;
    if(job==4)return (c<<8)|(2*c-t);
    if(job==5)return 150*n+40*t;
    return (c<<8)|bill(n,t);
}
struct Profile{
    int mask=0;
    bool same=true;
    Seq low{},high{};
    void set(int k,int l,int h){
        need(l>=0 && l<=h && h<=255 && k>=1 && k<=7,"profile");
        low[k]=l;high[k]=h;mask|=1<<(k-1);
    }
    int first()const{int x=1;while(x<=7&&!has(mask,x))x++;return x;}
    int last()const{int x=7;while(x&&!has(mask,x))x--;return x;}
    int normalize(){
        int b=256;
        for(int i=1;i<=7;i++)if(has(mask,i))b=std::min(b,int(low[i]));
        for(int i=1;i<=7;i++)if(has(mask,i)){low[i]-=b;high[i]-=b;}
        return b;
    }
    int width()const{return *std::max_element(high.begin(),high.end());}
    int release(int b,int job)const{
        if(job==3&&!same)return HOLD;
        int out=-1;
        for(int k=1;k<=7;k++)if(has(mask,k)){
            int a=raw(low[k]+b,k,job),z=raw(high[k]+b,k,job);
            if(a!=z || (out>=0&&out!=a))return HOLD;
            out=a;
        }
        return out;
    }
};
enum Kind {Quiet,Known,Uniform,Mass,Aligned,Spare,Wide,Narrow,Crate};
struct Spec{
    // A compact description of a block of codes, not persistent state.
    int kind=0,p=0,q=0,w=0,x=0,y=0,t=0,r=0;
    Seq a{},b{};
    auto fields()const{return std::tie(kind,p,q,w,x,y,t,r,a,b);}
    bool operator==(const Spec& z)const{return fields()==z.fields();}
    bool operator<(const Spec& z)const{return fields()<z.fields();}
};
inline int period(int mask){
    int l=1;for(int k=1;k<=7;k++)if(has(mask,k))l=std::lcm(l,k);return l;
}
inline int maximal(int m){
    int l=1;for(int k=m;k<=7;k++)l=std::lcm(l,k);return l;
}
inline int spare_slots(int m,int l,int phase,int w){
    int z=0;bool left=false,right=false;
    for(int k=m;k<=7;k++)if(l%k==0){
        int x=mod(-phase,k);
        if(x<=w)z+=1+(w-x)/k;
        left|=x==0;right|=(phase+w)%k==0;
    }
    return left&&right ? z:0;
}
// Generate all nondecreasing concave integer sequences bounded by top.
// Only the running partition is retained. Zero increments pad shorter shapes.
template<class F> void partitions(Seq& s,int n,int top,int step,F& f,int j=1){
    if(j>n){f();return;}
    for(int v=0;v<=std::min(step,top-s[j-1]);v++){
        s[j]=s[j-1]+v;
        partitions(s,n,top,v,f,j+1);
    }
}
template<class F> void crate_rows(Spec& s,int k,int phase,int slots,int left,int right,F& emit){
    if(k>7){
        if(left||right!=s.w)return;
        // A shared crate count c needs b in the intersection of these bands.
        for(int c=1;c<=9;c++){
            int low=0,high=255-s.w;
            for(int j=1;j<=7;j++)if(has(s.x,j)){
                low=std::max(low,2*j*(c-1)+1-s.a[j]);
                high=std::min(high,2*j*c-s.b[j]);
            }
            if(low<=high){emit(s,slots,256-s.w);return;}
        }
        return;
    }
    if(!has(s.x,k)){crate_rows(s,k+1,phase,slots,left,right,emit);return;}
    for(int l=mod(-phase,k);l<=s.w;l+=k)for(int h=l;h<=s.w&&h<=l+k;h+=k){
        s.a[k]=l;s.b[k]=h;
        crate_rows(s,k+1,phase,slots+1+(h!=l),std::min(l,left),std::max(h,right),emit);
    }
}

// Block generator for both directions of the codec. No materialized list,
// rank offsets, trained parameters, or stored answers. Some addresses are
// deliberately unused because the formulas overcount legal combinations.
template<class F> void blocks(F emit){
    for(int kind=Quiet;kind<=Uniform;kind++)for(int w=1;w<=255;w++)
        emit(Spec{kind,1,7,w},7*(w+1),256-w);
    for(int mask=1;mask<128;mask++)if(pop(mask)>=2){
        int q=7;while(!has(mask,q))q--;
        for(int n=0;n<=255;n++)emit(Spec{Mass,0,0,0,mask,n},pop(mask),256);
        int L=period(mask);
        for(int t=1;t<=divup(255,q);t++)for(int phase=0;phase<L;phase++)
            emit(Spec{Aligned,0,0,0,mask,phase,t},pop(mask),256);
    }
    for(int m=1;m<=6;m++){
        int maxL=maximal(m);
        for(int L=2*m;L<=maxL;L+=m){
            int test=1;
            for(int k=m;k<=7;k++)if(L%k==0)test=std::lcm(test,k);
            if(test!=L)continue;
            for(int w=1;w<=255;w++)for(int f=0;f<std::min(L,255-w+m);f++){
                if(L!=maxL && f+L>=255-w+m)continue;
                int slots=spare_slots(m,L,f,w);
                if(slots)emit(Spec{Spare,m,0,w,L,f},slots,256-w);
            }
        }
    }
    for(int p=1;p<=6;p++)for(int q=p+1;q<=7;q++){
        int d=q-p;
        for(int r=0;r<=(p+q-2)/d;r++){
            Spec s{Wide,p,q};s.r=r;
            auto endpoint=[&](){
                int u=s.a[r]+s.b[r];
                if(u<d*r||u>=d*(r+1))return;
                for(s.x=0;s.x<p-s.b[r];s.x++)for(s.y=0;s.y<q-s.a[r];s.y++)
                   for(s.t=1;s.t<=divup(255,q);s.t++)emit(s,(p+q)*(d+1)/2,256);
            };
            auto lower=[&](){
                for(int v=0;v<p;v++){
                    s.b[0]=v;
                    partitions(s.b,r,p-1,d,endpoint);
                }
            };
            partitions(s.a,r,q-1,d,lower);
        }
        for(int w=1;w<=6;w++){
            Spec s{Narrow,p,q,w};
            auto endpoint=[&](){
                // e=q-k0 and f=kW-p. A zero first deficit forces zero distance.
                for(s.x=s.a[1];s.x<=(s.a[1]?d:0);s.x++)
                    for(s.y=s.b[1];s.y<=(s.b[1]?d:0);s.y++)
                        emit(s,(w+1)*(d+1),256-w);
            };
            auto lower=[&](){partitions(s.b,w,w,d,endpoint);};
            partitions(s.a,w,w,d,lower);
        }
    }
    for(int w=1;w<=6;w++)for(int mask=1;mask<128;mask++)if(pop(mask)>=2){
        int m=1;while(!has(mask,m))m++;
        int L=period(mask);
        for(int f=0;f<std::min(L,255-w+m);f++){
            bool a=false,b=false;
            for(int k=1;k<=7;k++)if(has(mask,k)){a|=f%k==0;b|=(f+w)%k==0;}
            if(!a||!b)continue;
            Spec s{Crate,0,0,w,mask};
            crate_rows(s,1,f,0,256,0,emit);
        }
    }
}
} // namespace peach
