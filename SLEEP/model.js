/* SLEEP · Two-state extension, dimensionless units.
   M = matched, U = mismatched, k = attempt rate, c = chance of loss per
   attempt, d = extra mismatch hazard, low = common background hazard. */
const Sleep = (() => {
  const base = Object.freeze({h:2.4,k:1,c:.05,d:.10,low:.01});
  function check({h,k,c,d,low}) {
    if (![h,k,c,d,low].every(Number.isFinite) || h<=0 || k<0 || c<0 || c>1 || d<0 || low<0)
      throw new RangeError('Invalid rate, duration or loss probability.');
  }
  function yval(x,a) {
    if (!a) return 0;
    if (x<350) return Math.asinh(a*Math.sinh(x));
    return x + Math.log(a); // large positive arguments within supported ranges
  }
  // Asymptotic log survival ratio per unit time over complete cycles.
  function gain(p,h=p.h) {
    const {k,c,d}=p;
    if (!k || (!c && !d)) return 0;
    if (!h) return -k*c/2;  // h -> 0+
    const z=k+d;
    return yval(z*h/2,k*(1-c)/z)/h - k/2;
  }
  // Maximum probability of loss per switch attempt at a given dwell.
  function ceiling(p,h=p.h) {
    const {k,d}=p;
    if (!k) return null;
    if (!d || !h) return 0;
    const logSinh = x => x+Math.log(-Math.expm1(-2*x))-Math.LN2;
    return Math.max(0,-Math.expm1(Math.log1p(d/k)+logSinh(k*h/2)-logSinh((k+d)*h/2)));
  }
  function boundary(p) {
    if (!p.k || (!p.c && !p.d)) return {kind:'tie'};
    if (!p.d || p.c===1) return {kind:'fixed'};
    if (!p.c) return {kind:'switch'};
    let l=0,r=1;
    while(ceiling(p,r)<p.c && r<1e10) r*=2;
    if (r>=1e10) throw new RangeError('Crossover outside supported range.');
    for(let i=0;i<65;i++) {
      const m=(l+r)/2;
      if(ceiling(p,m)<p.c) l=m; else r=m;
    }
    return {kind:'cross',h:(l+r)/2};
  }
  function settled(p,h=p.h) {
    const z=p.k+p.d, x=z*h/2;
    if (!p.k) return .5; // no attracting composition, retain the neutral start
    return 1/(1+Math.exp(x+yval(x,p.k*(1-p.c)/z)));
  }
  // Exact propagation for one dwell, followed by a swap of M and U labels.
  // Divide by total after each dwell; accumulate log retention separately.
  function run(p,n,steady=false,h=p.h) {
    if(!Number.isInteger(n) || n<1 || !(h>0))throw new RangeError('Use complete cycles.');
    const {k,c,d,low}=p,z=k+d;
    const f=Math.exp(-z*h), b=z ? -Math.expm1(-z*h)*k*(1-c)/z : 0;
    const start=steady?settled(p,h):.5;
    let m=start,u=1-m,logR=0;
    for(let j=0;j<2*n;j++){
      const nextM=f*u, nextU=m+b*u, sum=nextM+nextU;
      logR+=Math.log(sum)-low*h;
      m=nextM/sum; u=nextU/sum;
    }
    const T=2*n*h,logF=-(low+d/2)*T, rel=logR-logF;
    return {h,n,start,T,logR,logF,rel,edge:rel/T,finalMatched:m};
  }
  // Holding h and n fixed, more losses at attempts cannot increase the
  // fresh surviving count. Vary c, with no change to the attempt rate.
  function finiteCeiling(p,n,steady=false,h=p.h){
    if (!p.k || steady) return ceiling(p,h);
    if (!p.d) return 0;
    let l=0,r=1;
    for(let i=0;i<58;i++){
      const c=(l+r)/2;
      if(run({...p,c},n,false,h).rel>0) l=c; else r=c;
    }
    return (l+r)/2;
  }
  return {base,check,gain,ceiling,boundary,settled,run,finiteCeiling};
})();
if(typeof module!=='undefined' && module.exports) module.exports=Sleep;
