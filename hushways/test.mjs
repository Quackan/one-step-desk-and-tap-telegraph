import {registerHooks} from 'node:module';
import {plan} from './router.js';
import {state,solve,edges} from './route.js';
import assert from 'node:assert/strict';
globalThis.location=new URL('http://127.0.0.1:8471/');
registerHooks({resolve(s,c,next){return s===location.href+'route.js'?next(new URL('./route.js',import.meta.url).href,c):next(s,c)}})
const a=await plan(location.origin,'Quietest walk to cinema in 10 min');console.log(a.answer,a.trace);
assert.equal(a.data.pick.path,'AEDC');
assert.equal(a.data.pick.hot,0);
assert.equal(a.data.best.mins,4);
assert.equal((await plan(location.origin,'Fastest step free walk to cinema')).data.pick.mins,6);
assert.equal((await plan(location.origin,'Step free movie in 5 min')).data.valid,0);
for(let show of [true,false])for(let i=-1;i<edges.length;i++)for(let step of [true,false])for(let goal of ['B','C','D','E','F','G']){
 Object.assign(state,{show,step,goal,closures:new Set([i])});
 let prev=Infinity;
 for(let t=1;t<=18;t++){
  const {pick}=solve('Quiet route in '+t+' min');
  if(pick){assert(pick.cost<=prev);prev=pick.cost;assert(pick.mins<=t);assert(!step||!pick.steps);assert(pick.path.endsWith(goal));if(i>=0){let [a,b]=edges[i];assert(!pick.path.includes(a+b)&&!pick.path.includes(b+a))}}
 }
}
console.log('6048 route configurations passed')
const original=fetch;let calls=0;globalThis.fetch=async(u,opts)=>{
 const s=String(u);if(!s.startsWith('https://raw.githubusercontent.com/'))return original(u,opts);
 calls++;assert(!s.includes('cinema'));return original(location.href+'pavilion/'+s.split('/').pop())
}
Object.assign(state,{peer:true,show:false,step:true,goal:'C',limit:10,closures:new Set()});
globalThis.confirm=()=>false;
let refused=await plan(location.origin,'Quiet to cinema');
assert(!calls);console.log('Denied',refused.answer);
globalThis.confirm=()=>true;let result=await plan(location.origin,'Quiet to cinema');
console.log('Allowed',calls,result.answer,result.trace);assert(result.answer.includes('Garden benches'));