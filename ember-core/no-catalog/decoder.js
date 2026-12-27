"use strict";
const mod=(x,m)=>(x%m+m)%m;
const has=(mask,k)=>mask&(1<<(k-1));
const gcd=(x,y)=>y?gcd(y,x%y):x;
const lcm=(x,y)=>x*y/gcd(x,y);
function period(mask){
  let n=1;
  for(let i=1;i<=7;i++)if(has(mask,i))n=lcm(n,i);
  return n;
}
function maxPeriod(m){let n=1;for(let i=m;i<=7;i++)n=lcm(n,i);return n}
function recipe(n,k,q){
  const t=Math.ceil(n/k),c=Math.ceil(t/2),g=n*150+t*40;
  if(q===0)return k;
  if(q===1)return 256*t+t*k-n;
  if(q===2)return t;
  if(q===3)return t*k-n;
  if(q===4)return 256*c+2*c-t;
  if(q===5)return g;
  return 256*c+Math.ceil((g+c*125)/1000);
}
// The walker uses bounded scratch arrays indexed by capacity or tray distance.
// It reads no stored list of blocks, replies or directory addresses.
function boot(id,bits){
  const slim=bits===32;
  let pos=1,blocks=0,result=null;
  const a=Array(12).fill(0),b=Array(12).fill(0);
  const l=Array(8).fill(0),h=Array(8).fill(0);
  let mode=0,p=1,q=7,w=0,x=0,y=0,t=0,r=0;
  const active=k=>l[k]<=h[k];
  function take(n,span,bounded=false){
    const next=pos+n*span;
    if(pos<=id&&id<next){
      let j=Math.floor((id-pos)/span),base=(id-pos)%span,k=0,rel=0,width=w;
      if(bounded){
        for(let c=1;c<=7;c++)if(active(c)){
          const count=h[c]-l[c]+1;
          if(j<count){k=c;rel=l[c]+j;break}
          j-=count;
        }
      }else if(mode<=2||mode===7){
        k=p+j%(q-p+1);rel=Math.floor(j/(q-p+1));
      }else if(mode===5){
        for(let c=p;c<=7;c++)if(x%c===0){
          const start=mod(-y,c),count=start>w?0:1+Math.floor((w-start)/c);
          if(j<count){k=c;rel=start+j*c;break}
          j-=count;
        }
      }else if(mode===6){
        for(let c=p;c<=q;c++){
          if(j<c){k=c;rel=t*c-j-((t-1)*p+1+x);break}
          j-=c;
        }
      }else{
        for(let c=1;c<=7;c++)if(has(x,c)){
          const count=l[c]===h[c]?1:2;
          if(j<count){k=c;rel=j===0?l[c]:h[c];break}
          j-=count;
        }
      }
      if(mode===6)width=t*q-y-((t-1)*p+1+x);
      if(!k||rel<0||rel>width||base+width>255)throw Error('Invalid trusted slot');
      result={mode,p,q,width,x,y,t,r,a:a.slice(),b:b.slice(),l:l.slice(),h:h.slice(),base,rel,k,id};
    }
    pos=next;blocks++;
  }
  for(mode=0;mode<=2;mode++)for(w=1;w<=255;w++)take(7*(w+1),256-w);
  for(x=1;x<128;x++){
    let size=0,largest=0;
    for(let k=1;k<=7;k++)if(has(x,k)){size++;largest=k}
    if(size<2)continue;
    function single(){
      let lo=256,hi=0;
      const mass=recipe(y,largest,5);
      for(let k=1;k<=7;k++)if(has(x,k)){
        const n=mode===3?(mass-40*Math.ceil(mass/(150*k+40)))/150:t*k-y%k;
        if(!Number.isInteger(n)||n<0||n>255||(mode===3&&recipe(n,k,5)!==mass))return false;
        l[k]=h[k]=n;
        lo=Math.min(lo,n);hi=Math.max(hi,n);
      }
      if(hi<=lo)return false;
      w=hi-lo;
      for(let k=1;k<=7;k++)if(has(x,k)){l[k]-=lo;h[k]-=lo}
      return true;
    }
    function anchor(){
      if(slim){if(single())take(size,256-w)}
      else {if(pos<=id&&id<pos+size*256&&!single())throw Error('unused anchor');take(size,256)}
    }
    mode=3;
    for(y=0;y<256;y++)anchor();
    const L=period(x);
    mode=4;
    for(t=1;t<=Math.ceil(255/largest);t++)for(y=0;y<L;y++)anchor();
  }
  mode=5;
  for(p=1;p<=6;p++){
    const top=maxPeriod(p);
    for(x=2*p;x<=top;x+=p){
      let z=1;for(let k=p;k<=7;k++)if(x%k===0)z=lcm(z,k);
      if(z!==x)continue;
      for(w=1;w<=255;w++)for(y=0;y<Math.min(x,255-w+p);y++){
        if(x!==top&&y+x>=255-w+p)continue;
        if(slim&&p===1&&w>6&&x%7===0&&x!==420&&y!==0&&(w+y)%7!==0)continue;
        let first=false,end=false,count=0;
        for(let k=p;k<=7;k++)if(x%k===0){
          const start=mod(-y,k);
          if(start<=w)count+=1+Math.floor((w-start)/k);
          if(start===0)first=true;
          if((y+w)%k===0)end=true;
        }
        if(first&&end)take(count,256-w);
      }
    }
  }
  function partitions(arr,n,top,step,callback,i=1){
    if(i>n){callback();return}
    for(let z=0;z<=Math.min(step,top-arr[i-1]);z++){
      arr[i]=arr[i-1]+z;
      partitions(arr,n,top,z,callback,i+1);
    }
  }
  function extremes(j,span){
    let u=100000,v=100000;
    for(let k=p;k<=q;k++)if(active(k)){
      u=Math.min(u,(q-k)*j+l[k]);v=Math.min(v,(k-p)*j+span-h[k]);
    }
    return [u,v];
  }
  function wide(){
    const start=(t-1)*p+1+x,end=t*q-y;
    w=end-start;
    if(end>255||w<7)return;
    l.fill(255);h.fill(0);
    let lo=256,hi=-1,n=0;
    for(let k=p;k<=q;k++){
      let u=start,v=end;
      for(let j=0;j<=r;j++){
        u=Math.max(u,(t+j-1)*k+1-j*q+a[j]);
        v=Math.min(v,(t+j)*k-j*p-b[j]);
      }
      if(u<=v){
        l[k]=u-start;h[k]=v-start;lo=Math.min(lo,u);hi=Math.max(hi,v);n+=v-u+1;
      }
    }
    if(!active(p)||!active(q)||lo!==start||hi!==end)return;
    for(let j=0;j<=r;j++){
      if(extremes(t-1+j,w)[0]+start-(t-1)*q-1!==a[j]||extremes(t+j,w)[1]+t*p-end!==b[j])return;
    }
    take(n,256-w,true);
  }
  function narrow(){
    l.fill(255);h.fill(0);let n=0;
    for(let k=p;k<=q;k++){
      let u=Number(k>q-x),v=w-Number(k<p+y);
      for(let j=1;j<=w;j++){
        u=Math.max(u,a[j]-(q-k)*j);v=Math.min(v,w-b[j]+(k-p)*j);
      }
      if(u<=v){l[k]=u;h[k]=v;n+=v-u+1}
    }
    if(!active(p)||!active(q)||!active(q-x)||!active(p+y)||l[q-x]!==0||h[p+y]!==w)return;
    for(let j=1;j<=w;j++){
      const [u,v]=extremes(j,w);
      if(u!==a[j]||v!==b[j])return;
    }
    take(n,256-w,true);
  }
  for(p=1;p<=6;p++)for(q=p+1;q<=7;q++){
    const d=q-p;
    mode=6;
    for(r=0;r<=Math.floor((p+q-2)/d);r++){
      a[0]=0;
      function end(){
        const u=a[r]+b[r];if(u<d*r||u>=d*(r+1))return;
        for(x=0;x<p-b[r];x++)for(y=0;y<q-a[r];y++)
          for(t=1;t<=Math.ceil(255/q);t++)slim?wide():take((p+q)*(d+1)/2,256);
      }
      partitions(a,r,q-1,d,()=>{for(let z=0;z<p;z++){b[0]=z;partitions(b,r,p-1,d,end)}});
    }
    mode=7;
    for(w=1;w<=6;w++){
      a[0]=b[0]=0;
      const end=()=>{
        for(x=a[1];x<=(a[1]?d:0);x++)for(y=b[1];y<=(b[1]?d:0);y++)
          slim?narrow():take((w+1)*(d+1),256-w);
      };
      partitions(a,w,w,d,()=>partitions(b,w,w,d,end));
    }
  }
  mode=8;
  function rows(k,ph,sz,left,right){
    if(k>7){
      if(left!==0||right!==w)return;
      if(slim){
        for(let z=1;(z-1)*q+1<=z*p+w;z++){
          let low=0,high=255-w;
          for(let i=p;i<=q;i++)if(has(x,i)){
            low=Math.max(low,(z-1)*i+1-l[i]);high=Math.min(high,z*i-h[i]);
          }
          if(low<=high)return;
        }
      }
      for(let c=1;c<=9;c++){
        let low=0,high=255-w;
        for(let i=p;i<=q;i++)if(has(x,i)){
          low=Math.max(low,2*i*(c-1)+1-l[i]);high=Math.min(high,2*c*i-h[i]);
        }
        if(low>high)continue;
        if(!slim){take(sz,256-w);return}
        for(let b=low;b<=high;b++){
          let value=recipe(b+l[p],p,6),ok=true;
          for(let i=p;i<=q;i++)if(has(x,i)&&
              (recipe(b+l[i],i,6)!==value||recipe(b+h[i],i,6)!==value)){ok=false;break}
          if(ok){take(sz,256-w);return}
        }
      }
      return;
    }
    if(!has(x,k)){rows(k+1,ph,sz,left,right);return}
    for(let u=mod(-ph,k);u<=w;u+=k)for(let v=u;v<=w&&v<=u+k;v+=k){
      l[k]=u;h[k]=v;rows(k+1,ph,sz+1+Number(v!==u),Math.min(left,u),Math.max(right,v));
    }
  }
  for(w=1;w<=6;w++)for(x=1;x<128;x++){
    p=1;q=7;while(!has(x,p))p++;while(!has(x,q))q--;
    if(q===p)continue;
    const L=period(x);
    for(let f=0;f<Math.min(L,255-w+p);f++){
      let left=false,right=false;
      for(let k=p;k<=q;k++)if(has(x,k)){
        if(f%k===0)left=true;if((w+f)%k===0)right=true;
      }
      if(left&&right)rows(1,f,0,256,0);
    }
  }
  if(!result)throw Error('No compatible record');
  function layers(values,n){
    let packed=values[0];
    for(let level=1;level<=6;level++){
      let length=0;
      for(let i=1;i<=n;i++)if(values[i]-values[i-1]>=level)length++;
      packed|=length<<(3*level);
    }
    return packed;
  }
  const last=result.mode===6?result.r:result.mode===7?result.width:0;
  result.a=layers(result.a,last);result.b=layers(result.b,last);
  result.visited=blocks;result.allocated=pos-1;
  return result;
}
function boundary(x,j){
  let v=x&7;
  for(let i=0;i<6;i++){x>>>=3;v+=Math.min(j,x&7)}
  return v;
}
function release(rec,job){
  const {mode,p,q,width:w,x,y,t:anchor,r,a,b,l,h,base,rel,k}=rec;
  const n=base+rel,out=recipe(n,k,job),t=Math.ceil(n/k),c=Math.ceil(t/2);
  if(mode===0)return -1;
  if(mode<=2){
    if(job===3)return mode===2?out:-1;
    return recipe(base,k,job)===recipe(base+w,k,job)?out:-1;
  }
  if(mode===5)return job===3&&mod(y-base,x)<p?out:-1;
  if(mode===6){
    const j=t-anchor,d=base-((anchor-1)*p+1+x);
    return (job===2||job===4)&&j>=0&&j<=r&&d>=q*j-boundary(a,j)&&d<=p*j+boundary(b,j)?out:-1;
  }
  if(mode===7){
    const i=job===6?2*c-2:t-1,j=job===6?2*c:t;
    if(![2,4,6].includes(job)||c===0||base<i*q+1-boundary(a,i)||base>j*p-w+boundary(b,j))return -1;
    if(job===6&&recipe(base,q-x,6)!==recipe(base+w,p+y,6))return -1;
    return out;
  }
  for(let i=1;i<=7;i++)if(has(x,i)){
    if(recipe(base+l[i],i,job)!==out||recipe(base+h[i],i,job)!==out)return -1;
  }
  return out;
}
