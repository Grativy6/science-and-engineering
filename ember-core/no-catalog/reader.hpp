#pragma once
#include "arithmetic.hpp"

namespace peach {
// Arrival windows. At j trays the valid b interval is
// [1+max_k((j-1)k-low[k]), min_k(j*k-high[k])].
inline int alpha(const Profile& v,int q,int j){
    int a=10000;
    for(int k=1;k<=7;k++)if(has(v.mask,k))a=std::min(a,(q-k)*j+v.low[k]);
    return a;
}
inline int beta(const Profile& v,int p,int w,int j){
    int a=10000;
    for(int k=1;k<=7;k++)if(has(v.mask,k))a=std::min(a,(k-p)*j+w-v.high[k]);
    return a;
}
inline Spec classify(const Profile& v){
    int p=v.first(),q=v.last(),w=v.width();
    need(p<=q&&w>=1,"empty or singleton prior");
    if(p==q)return {v.same?Uniform:Known,1,7,w};
    // Use the same fixed range regardless of the owner's actual slot.
    int mass=-1,tr=-1,fill=-1;
    bool dispatch=false;
    for(int b=0;b<=255-w;b++){
        if(mass<0&&v.release(b,5)!=HOLD)mass=b;
        if(tr<0&&v.release(b,2)!=HOLD)tr=b;
        if(fill<0&&v.release(b,3)!=HOLD)fill=b+v.release(b,3);
        if(w<=6&&v.release(b,6)!=HOLD)dispatch=true;
    }
    if(mass>=0)return {Mass,0,0,0,v.mask,mass+v.low[q]};
    if(tr>=0&&fill>=0)return {Aligned,0,0,0,v.mask,mod(fill-tr,period(v.mask)),v.release(tr,2)};
    if(fill>=0){
        if(dispatch)return {Crate,0,0,w,v.mask,0,0,0,v.low,v.high};
        int L=period(v.mask);
        need(fill<L,"first fill");
        if(fill+L>=255-w+p)L=maximal(p);
        return {Spare,p,0,w,L,fill};
    }
    if(tr<0&&!dispatch)return {Quiet,1,7,w};
    if(w<=6){
        Spec s{Narrow,p,q,w};
        for(int j=0;j<=w;j++){s.a[j]=alpha(v,q,j);s.b[j]=beta(v,p,w,j);}
        s.x=q-p;s.y=q-p;
        for(int k=p;k<=q;k++)if(has(v.mask,k)){
            if(!v.low[k])s.x=std::min(s.x,q-k);
            if(v.high[k]==w)s.y=std::min(s.y,k-p);
        }
        return s;
    }
    need(tr>0,"wide tray anchor");
    int t=v.release(tr,2);
    Spec s{Wide,p,q,0,tr-(t-1)*p-1,t*q-(tr+w),t};
    for(int j=0;j<12;j++){
        int a=alpha(v,q,t-1+j)+tr-(t-1)*q-1;
        int b=beta(v,p,w,t+j)+t*p-w-tr;
        if(a+b<j*(q-p))break;
        need(a>=0&&a<q&&b>=0&&b<p,"wide envelopes");
        s.a[j]=a;s.b[j]=b;s.r=j;
    }
    return s;
}
inline int anchor(const Spec& s){return (s.t-1)*s.p+1+s.x;}
inline Profile reconstruct(const Spec& s){
    Profile v;
    int largest=7;
    while(largest>0&&!has(s.x,largest))largest--;
    need(largest>0,"empty mask");
    for(int k=1;k<=7;k++)if(has(s.x,k)){
        if(s.kind==Crate){v.set(k,s.a[k],s.b[k]);continue;}
        int n=0;
        if(s.kind==Aligned)n=s.t*k-s.y%k;
        else{
            int grams=raw(s.y,largest,5);
            int t=divup(grams,150*k+40);
            need(grams>=40*t&&(grams-40*t)%150==0,"invalid anchor");
            n=(grams-40*t)/150;
            need(raw(n,k,5)==grams,"false anchor");
        }
        v.set(k,n,n);
    }
    v.normalize();
    return v;
}
// An integer concave sequence grows in at most six layers. Encode their
// lengths in six 3-bit fields. Evaluation never uses a data-dependent index.
inline unsigned slopes(const Seq& s,int last){
    unsigned packed=s[0];
    for(int layer=1;layer<=6;layer++){
        int length=0;
        for(int i=1;i<=last;i++)length+=int(s[i]-s[i-1]>=layer);
        need(length<=6,"slope length");
        packed|=unsigned(length)<<(3*layer);
    }
    return packed;
}
inline int boundary(unsigned packed,int j){
    int value=packed&7;
    for(int i=0;i<6;i++){
        packed>>=3;
        value+=std::min(j,int(packed&7));
    }
    return value;
}
struct Reader{
    Spec s;
    Profile view;
    int width=0,offset=0,k=0,base=0;
    U id=0;
    unsigned lower=0,upper=0;
    int stock()const{return base+offset;}
    int ask(int job)const{
        need(job>=0&&job<=6,"job");
        int n=stock(),out=raw(n,k,job);
        if(s.kind==Quiet)return HOLD;
        if(s.kind==Known||s.kind==Uniform){
            if(job==3)return s.kind==Uniform?out:HOLD;
            return raw(base,k,job)==raw(base+width,k,job)?out:HOLD;
        }
        if(s.kind==Mass||s.kind==Aligned||s.kind==Crate)return view.release(base,job);
        if(s.kind==Spare)return job==3 && mod(s.y-base,s.x)<s.p ? out:HOLD;
        int t=tray(n,k);
        if(s.kind==Wide){
            if(job!=2&&job!=4)return HOLD;
            int z=t-s.t,d=base-anchor(s);
            return z>=0&&z<=s.r&&d>=s.q*z-boundary(lower,z)&&d<=s.p*z+boundary(upper,z)?out:HOLD;
        }
        need(s.kind==Narrow,"mode");
        if(job!=2&&job!=4&&job!=6)return HOLD;
        int c=divup(t,2);
        if(!c)return HOLD;
        int i=job==6?2*c-2:t-1,j=job==6?2*c:t;
        int lo=i*s.q+1-boundary(lower,i);
        int hi=j*s.p-width+boundary(upper,j);
        if(base<lo||base>hi)return HOLD;
        if(job==6){
            int low=base,high=base+width;
            if(bill(low,tray(low,s.q-s.x))!=bill(high,tray(high,s.p+s.y)))return HOLD;
        }
        return out;
    }
    bool move(int step){
        need(step!=0&&step>=-3&&step<=3,"movement");
        if(base+step<0||base+step+width>255)return false;
        base+=step;id+=step;
        return true;
    }
};
// The owner ordinal within a block is computed from its defining parameters.
inline int slot(const Spec& s,int rel,int k){
    if(s.kind<=Uniform||s.kind==Narrow)return rel*(s.q-s.p+1)+k-s.p;
    if(s.kind==Wide)return (k-s.p)*(k+s.p-1)/2+s.t*k-anchor(s)-rel;
    int a=0;
    if(s.kind==Spare){
        for(int j=s.p;j<=7;j++)if(s.x%j==0){
            int x=mod(-s.y,j);
            if(j==k){need(rel>=x&&(rel-x)%k==0,"owner remainder");return a+(rel-x)/k;}
            if(x<=s.w)a+=1+(s.w-x)/j;
        }
    }else for(int j=1;j<=7;j++)if(has(s.x,j)){
        if(j==k)return a+int(s.kind==Crate&&rel!=s.a[k]);
        a+=1+(s.kind==Crate&&s.a[j]!=s.b[j]);
    }
    throw std::invalid_argument("owner not covered");
}
inline Reader restore(const Spec& s,int ordinal,int b,U id){
    Reader d{s,{},s.w,0,0,b,id};
    if(s.kind<=Uniform||s.kind==Narrow){
        d.offset=ordinal/(s.q-s.p+1);d.k=s.p+ordinal%(s.q-s.p+1);
    }else if(s.kind==Wide){
        int x=anchor(s);
        d.width=s.t*s.q-s.y-x;
        for(int j=s.p;j<=s.q;j++){
            if(ordinal<j){d.k=j;d.offset=s.t*j-ordinal-x;break;}
            ordinal-=j;
        }
    }else if(s.kind==Spare){
        for(int j=s.p;j<=7;j++)if(s.x%j==0){
            int x=mod(-s.y,j),z=x>s.w?0:1+(s.w-x)/j;
            if(ordinal<z){d.k=j;d.offset=x+ordinal*j;break;}
            ordinal-=z;
        }
    }else{
        d.view=reconstruct(s);d.width=d.view.width();
        for(int j=1;j<=7;j++)if(has(s.x,j)){
            int z=1+(d.view.low[j]!=d.view.high[j]);
            if(ordinal<z){d.k=j;d.offset=ordinal?d.view.high[j]:d.view.low[j];break;}
            ordinal-=z;
        }
    }
    need(d.k>=1 && d.k<=7 && d.offset>=0 && d.offset<=d.width &&
         d.width>=1 && b>=0 && b+d.width<=255,"invalid slot");
    if(s.kind==Wide||s.kind==Narrow){
        int last=s.kind==Wide?s.r:s.w;
        d.lower=slopes(s.a,last);d.upper=slopes(s.b,last);
    }
    d.s.a.fill(0);d.s.b.fill(0);
    return d;
}
// Cold operations. Always walk the same finite generator, never a persistent
// lookup directory. A valid code is a trusted atomic output of enroll().
inline Reader decode(U id){
    Spec chosen;int order=-1,b=0;
    U cursor=1;
    blocks([&](const Spec& s,int n,int span){
        U end=cursor+U(n)*span;
        if(cursor<=id&&id<end){chosen=s;order=int((id-cursor)/span);b=int((id-cursor)%span);}
        cursor=end;
    });
    need(order>=0,"blank or out of range");return restore(chosen,order,b,id);
}
inline U enroll(Profile p,int stock,int k){
    need(k>=1&&k<=7&&has(p.mask,k)&&p.low[k]<=stock&&stock<=p.high[k],"invalid owner");
    int b=p.normalize();
    auto target=classify(p);
    int pos=slot(target,stock-b,k);
    U cursor=1,result=0;
    blocks([&](const Spec& s,int n,int span){
        if(s==target){
            need(!result && pos>=0 && pos<n && b<span,"ambiguous rank");
            result=cursor+U(pos)*span+b;
        }
        cursor+=U(n)*span;
    });
    need(result>0 && result<(1ULL<<33),"no code");return result;
}
} // namespace peach
