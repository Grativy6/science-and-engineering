// Node 18+, no packages. Only read the two data blocks from the saved HTML.
'use strict';
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'Between-Ticks.html'),'utf8');
const table=JSON.parse(html.split('id="groups">')[1].split('</script>')[0]);
const pairs=html.split('id="records">')[1].split('</script>')[0].trim().split(/\r?\n/).map(row=>row.split(','));
const hold=i=>table.reduce((k,[x],index)=>i>=x?index:k,-1);
const decide=(state,j)=>j>=table[state][1]?'M':'E';
const state=k=>({state:k,bits:k.toString(2).padStart(5,'0'),cutoff:table[k][1]});
const entry=(k,j)=>({...state(k),decision:decide(k,j)});
const timing=([period,delay,error1,error2])=>({period,delay,error1,error2});
function replay(row){
  const i=+row[0], h=+row[1], j=+row[2], a=hold(i), b=hold(h);
  assert(a<b && decide(a,j)==='M' && decide(b,j)==='E');
  return {sharedSecond:j,
    M:{first:i,...entry(a,j),...timing(row.slice(3,7))},
    E:{first:h,...entry(b,j),...timing(row.slice(7,11))},
    useLeftForBoth:decide(a,j),useRightForBoth:decide(b,j)};
}
const args=process.argv.slice(2),uint=s=>/^\d+$/.test(s);
let out;
if (args.length===1 && args[0]==='check') {
  assert.equal(table.length,21);
  const keys=new Set();
  for (const row of pairs) {
    const {M,E}=replay(row);
    keys.add(M.state+','+E.state);
  }
  assert.equal(pairs.length,210);
  assert.equal(keys.size,210);
  for (let a=0;a<20;a++) for (let b=a+1;b<21;b++) assert(keys.has(a+','+b));
  out={states:table.length,pairs:keys.size,passed:true};
} else if (args.length===3 && args[0]==='codes' && args.slice(1).every(uint)
           && +args[1]<4194304 && +args[2]<8388608) {
  out=entry(hold(+args[1]),+args[2]);
} else if (!args.length || (args.length===2 && args.every(uint) && +args[0]<+args[1] && +args[1]<=20)) {
  const [a=0,b=1]=args.map(Number);
  out=replay(pairs.find(r=>hold(+r[0])===a && hold(+r[1])===b));
} else {
  console.error('node play.cjs [lower-state higher-state] | codes I J | check');
  process.exit(2);
}
console.log(JSON.stringify({synthetic:true,...out},null,2));
