#pragma once
#include "reader.hpp"
namespace peach {
// From each certificate recover the largest intervals satisfying its linear
// inequalities. A certificate is impossible if even those intervals miss
// one of the required extrema. This pruning needs no earlier records.
inline bool attainable(const Spec& s,Profile& available){
    // This ONE additional restriction is empirical for the two named labs.
    // An unknown family must use the general format unless preflight succeeds.
    if(s.kind==Spare && s.p==1 && s.w>6 && s.x%7==0 && s.x!=420 && s.y!=0)
        return (s.w+s.y)%7==0;
    if(s.kind==Wide){
        int t=s.t,p=s.p,q=s.q,x=anchor(s),y=q*t-s.y;
        if(y>255||y-x<7)return false;
        Profile& v=available;
        for(int k=p;k<=q;k++){
            int l=x,h=y;
            for(int j=0;j<=s.r;j++){
                l=std::max(l,(t+j-1)*k+1-j*q+s.a[j]);
                h=std::min(h,(t+j)*k-j*p-s.b[j]);
            }
            if(l<=h)v.set(k,l,h);
        }
        if(!has(v.mask,p)||!has(v.mask,q)||v.width()!=y||v.normalize()!=x)return false;
        for(int j=0;j<=s.r;j++){
            if(alpha(v,q,t-1+j)+x-(t-1)*q-1!=s.a[j] ||
               beta(v,p,y-x,t+j)+t*p-y!=s.b[j])return false;
        }
        return true;
    }
    if(s.kind==Narrow){
        int p=s.p,q=s.q,w=s.w;
        Profile& v=available;
        for(int k=p;k<=q;k++){
            int l=int(k>q-s.x),h=w-int(k<p+s.y);
            for(int j=1;j<=w;j++){
                l=std::max(l,s.a[j]-(q-k)*j);
                h=std::min(h,w-s.b[j]+(k-p)*j);
            }
            if(l<=h)v.set(k,l,h);
        }
        if(!has(v.mask,p)||!has(v.mask,q)||!has(v.mask,q-s.x)||!has(v.mask,p+s.y)||
           v.low[q-s.x]!=0||v.high[p+s.y]!=w)return false;
        for(int j=1;j<=w;j++)
            if(alpha(v,q,j)!=s.a[j]||beta(v,p,w,j)!=s.b[j])return false;
        return true;
    }
    if(s.kind==Aligned||s.kind==Mass){
        int q=7;while(!has(s.x,q))q--;
        int m=raw(s.y,q,5),lo=256,hi=0;
        for(int k=1;k<=q;k++)if(has(s.x,k)){
            int n=s.t*k-s.y%k;
            if(s.kind==Mass){
                int t=divup(m,150*k+40);
                if(m<40*t || (m-40*t)%150)return false;
                n=(m-40*t)/150;
                if(raw(n,k,5)!=m)return false;
            }
            if(n>255)return false;
            lo=std::min(lo,n);hi=std::max(hi,n);
        }
        return hi>lo;
    }
    if(s.kind==Crate){
        int p=1,q=7;
        while(!has(s.x,p))p++;
        while(!has(s.x,q))q--;
        // No simultaneous tray answer, otherwise this would be Aligned.
        for(int t=1;(t-1)*q+1<=t*p+s.w;t++){
            int lo=0,hi=255-s.w;
            for(int k=p;k<=q;k++)if(has(s.x,k)){
                lo=std::max(lo,(t-1)*k+1-s.a[k]);hi=std::min(hi,t*k-s.b[k]);
            }
            if(lo<=hi)return false;
        }
        for(int c=1;c<=9;c++){
            int lo=0,hi=255-s.w;
            for(int k=p;k<=q;k++)if(has(s.x,k)){
                lo=std::max(lo,2*(c-1)*k+1-s.a[k]);hi=std::min(hi,2*c*k-s.b[k]);
            }
            for(int b=lo;b<=hi;b++){
                bool yes=true;
                int first=raw(b+s.a[p],p,6);
                for(int k=p;k<=q;k++)if(has(s.x,k))
                    if(raw(b+s.a[k],k,6)!=first||raw(b+s.b[k],k,6)!=first){yes=false;break;}
                if(yes)return true;
            }
        }
        return false;
    }
    return true;
}
inline int trimmed_span(const Spec& s,int span){
    if(s.kind==Wide)return 256-(s.t*s.q-s.y-anchor(s));
    if(s.kind==Aligned||s.kind==Mass)return 256-reconstruct(s).width();
    return span;
}
inline int occupants(const Profile& p){
    int n=0;
    for(int k=1;k<=7;k++)if(has(p.mask,k))n+=1+p.high[k]-p.low[k];
    return n;
}
template<class F> void corpus_blocks(F visit){
    blocks([&](const Spec& s,int n,int span){
        Profile allowed;
        if(!attainable(s,allowed))return;
        if(allowed.mask)n=occupants(allowed);
        visit(s,n,trimmed_span(s,span),allowed);
    });
}
inline int compact_slot(const Spec& s,const Profile& allowed,int r,int k){
    if(!allowed.mask)return slot(s,r,k);
    int j=0;
    for(int i=1;i<k;i++)if(has(allowed.mask,i))j+=allowed.high[i]-allowed.low[i]+1;
    need(has(allowed.mask,k) && allowed.low[k]<=r && r<=allowed.high[k],"not encodable");
    return j+r-allowed.low[k];
}
inline Reader unpack32(const Spec& s,const Profile& allowed,int j,int b,U id){
    if(!allowed.mask)return restore(s,j,b,id);
    for(int k=1;k<=7;k++)if(has(allowed.mask,k)){
        int count=allowed.high[k]-allowed.low[k]+1;
        if(j<count)return restore(s,slot(s,allowed.low[k]+j,k),b,id);
        j-=count;
    }
    throw std::invalid_argument("invalid ordinal");
}
inline Reader decode32(U id){
    Spec chosen;Profile allowed;
    int j=-1,b=0;
    U cursor=1;
    corpus_blocks([&](const Spec& s,int n,int span,const Profile& slots){
        U end=cursor+U(n)*span;
        if(cursor<=id&&id<end){
            chosen=s;allowed=slots;j=int((id-cursor)/span);b=int((id-cursor)%span);
        }
        cursor=end;
    });
    need(j>=0,"blank or out of range");return unpack32(chosen,allowed,j,b,id);
}
inline U enroll32(Profile p,int stock,int k){
    need(k>=1&&k<=7&&has(p.mask,k)&&p.low[k]<=stock&&stock<=p.high[k],"invalid owner");
    int b=p.normalize();
    auto target=classify(p);
    U cursor=1,result=0;
    corpus_blocks([&](const Spec& s,int n,int span,const Profile& allowed){
        if(s==target){
            int j=compact_slot(s,allowed,stock-b,k);
            need(!result && j>=0 && j<n && b<span,"ambiguous rank");
            result=cursor+U(j)*span+b;
        }
        cursor+=U(n)*span;
    });
    need(result>0 && result<(1ULL<<32),"outside 32-bit domain");
    return result;
}
} // namespace peach
