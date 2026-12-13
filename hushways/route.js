export const places={A:['South gate',92,342],B:['Arena',306,312],C:['Cinema',653,226],D:['Studio',479,93],E:['Gardens',217,119],F:['Pier',505,397],G:['Tea room',371,202]};
export const edges=[['A','B',2,3],['B','C',2,3,1],['B','F',2,2],['F','C',2,2],['A','E',3,0],['E','D',4,0],['D','C',3,0],['E','G',2,1],['G','C',3,1],['B','G',1,2,1],['D','G',2,1],['A','F',5,1],['G','F',2,1]];
export const state={closures:new Set(),show:false,step:false,goal:'C',limit:10};
export const loud=e=>Math.min(3,e[3]+(state.show&&(e[0]==='G'||e[1]==='G'||e[0]==='F'||e[1]==='F')?1:0));
export const place=id=>places[id][0];
export function parse(request){
 const s=request.toLowerCase().replaceAll('-',' ');
 const goal=Object.keys(places).find(k=>k!=='A'&&s.includes(place(k).toLowerCase()))||(/film|movie/.test(s)?'C':state.goal);
 const limit=+(s.match(/\b(\d{1,3})\s*(min|m\b)/)?.[1]||state.limit);
 const step=/step free|wheelchair|no sta|avoid st|without st|accessible|stroller/.test(s)?true:/stairs (ok|fine|allowed)/.test(s)?false:state.step;
 const fast=/fast|quick|shortest|hurry/.test(s);
 return {goal,limit,step,fast}
}
export function solve(request){
 const q=parse(request),all=[];
 function visit(node,path,steps,mins,hot,cost){
 if(node===q.goal){all.push({path,steps,mins,hot,cost});return}
 edges.forEach((e,i)=>{
  const [a,b,m,,st]=e,other=a===node?b:b===node?a:null;
  if(!other||path.includes(other)||state.closures.has(i)||q.step&&st)return;
  visit(other,path+other,steps||!!st,mins+m,hot+(loud(e)>=2?m:0),cost+m*loud(e)**2)
 })
 }
 visit('A','A',false,0,0,0)
 const quickest=(a,b)=>a.mins-b.mins||a.cost-b.cost,quiet=(a,b)=>a.cost-b.cost||a.mins-b.mins;
 all.sort(quickest);let best=all[0],valid=all.filter(v=>v.mins<=q.limit).sort(q.fast?quickest:quiet);
 let pick=valid[0],route=v=>[...v.path].map(place).join(' → ');
 let answer=!best?'No connected route meets the access requirement. Reopen a path.':!pick?'No route fits '+q.limit+' min. Allow '+(best.mins-q.limit)+' more for '+route(best)+' ('+best.mins+' min).':route(pick)+'. '+pick.mins+' min, '+(pick.steps?'includes stairs':'step-free')+', '+pick.hot+' min in loud zones. '+(pick.mins>best.mins?'Spend '+(pick.mins-best.mins)+' extra min'+(best.hot>pick.hot?' to avoid '+(best.hot-pick.hot)+' min of loud paths.':' for a lower noise score.'):pick.hot?'This walk includes loud paths.':'No loud paths on this walk.');
 return {q,best,pick,answer,options:all.length,valid:valid.length,frontier:all.filter((v,i)=>!all.slice(0,i).some(o=>o.cost<=v.cost))}
}
export function registerActions(actions){actions.register({name:'compare_walks',description:'Enumerate simple paths from South gate. Return current choices under time, step and closure constraints with their cost.',effect:'read',inputSchema:{type:'object',properties:{request:{type:'string',maxLength:220}},required:['request'],additionalProperties:false},execute:({request})=>{const r=solve(request);state.last=r;return r}})}
