import {places,place,edges,state,loud} from './route.js';
import {plan} from './router.js';
const $=id=>document.getElementById(id);
let seed=82,rand=()=>((seed=seed*16807%2147483647)/2147483647);
for(let i=0;i<125;i++){
 const x=rand()*630,y=rand()*381,r=3+rand()*7;
 if((x<270&&y<107)||(x<89&&y<214)||(x>480&&y>135&&x<570&&y<200)||(x>280&&x<379&&y>364))$('trees').innerHTML+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+(i%2?'#85b283':'#6e9d78')+'" stroke="#dbe9c6" stroke-width="1.6"/>';
}
Object.keys(places).slice(1).forEach(id=>$('dest').add(new Option(place(id),id)));
edges.forEach(([a,b],i)=>$('closed').add(new Option('Close '+place(a)+' – '+place(b),i)));
let last='',busy=false;
function draw(r){
 let path=r?.pick?.path||'';
 $('paths').innerHTML=edges.map((e,i)=>{
 let [a,b,m,,s]=e,[,x,y]=places[a],[,X,Y]=places[b],on=path.includes(a+b)||path.includes(b+a),c=state.closures.has(i),color=['#77ae94','#ca922c','#df653f','#ba4931'][loud(e)];
 const l='<path d="M'+x+' '+y+'L'+X+' '+Y+'" fill="none" stroke-linecap="round" ';
 return l+'stroke="#fffdf4" stroke-width="'+(on?20:11)+'"/>'+l+'stroke="'+(c?'#84796d':on?'#0b5345':color)+'" stroke-width="'+(on?14:6)+'" '+(c?'stroke-dasharray="4 11"':'')+'/>'+(on?l+'stroke="#c8fba6" stroke-width="3" stroke-dasharray="6 9"/>':'')+'<text class="dist" x="'+((x+X)/2-5)+'" y="'+((y+Y)/2+4)+'">'+(c?'×':m+(s?' ▥':''))+'</text>'
 }).join('');
 $('nodes').innerHTML=Object.entries(places).map(([id,[name,x,y]])=>'<g class="node" data-id="'+id+'" '+(id==='A'?'':'tabindex="0" role="button" aria-label="Walk to '+name+'"')+'><circle cx="'+x+'" cy="'+y+'" r="13" fill="'+(state.goal===id?'#d1fb8a':path.includes(id)?'#fff':'#f7f3df')+'" stroke="#092c26" stroke-width="5"/><text x="'+x+'" y="'+(y+(['B','F','A'].includes(id)?38:-24))+'" text-anchor="middle">'+name+'</text></g>').join('');
 for(const el of $('nodes').children)if(el.dataset.id!=='A'){el.onclick=()=>{$('dest').value=el.dataset.id;run()};el.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();el.onclick()}}}
}
function sync(){
 $('limit').max=Math.max(state.limit,20);$('limit').value=state.limit;$('dest').value=state.goal;$('minutes').textContent=state.limit+' min';$('step').checked=state.step;$('event').textContent=state.show?'After the show':'Afternoon'
}
async function run(query=''){
 if(busy){last=query||'Quiet walk';return}
 busy=true;
 try{
 Object.assign(state,{peer:$('peer').checked,show:$('show').checked,step:$('step').checked,limit:+$('limit').value,goal:$('dest').value,closures:new Set([+$('closed').value])});
 const result=await plan(new URL('.',location.href).href,query||'Quiet walk');
 const r=result.data; $('peer').checked=false;
 if(!r){$('plan').textContent=result.answer;$('trace').textContent='No route calculation requested.';$('front').replaceChildren();draw(null);return}
 Object.assign(state,{step:r.q.step,goal:r.q.goal,limit:r.q.limit});sync();draw(r);
 $('plan').innerHTML='<small>'+(r.pick?(r.q.fast?'Fastest walk':'Lowest noise score'):'No feasible walk')+'</small>'+(r.pick?'<div class="row"><div><b>'+r.pick.mins+'</b> min<em>walking</em></div><div><b>'+r.pick.hot+'</b> min<em>in loud zones</em></div></div>':'')+'<p></p>';
 $('plan').querySelector('p').textContent=result.answer;
 if(!r.pick&&r.best){let b=document.createElement('button');b.textContent='Allow '+r.best.mins+' minutes';b.onclick=()=>{$('limit').value=r.best.mins;run()};$('plan').append(b)}
 $('trace').innerHTML='<div>'+result.trace.filter(e=>e[0]==='agent'||e[0]==='tool'&&e[1]==='website_compare_walks').map(e=>['concierge','navigator','rest_guide','website_compare_walks'].includes(e[1])?e[1]:'peer').join(' → ')+'</div><span>'+r.options+' simple paths · '+r.valid+' within budget</span><div>Closed edges excluded. '+(r.q.step?'Stairs excluded. ':'')+'Ranked by '+(r.q.fast?'minutes, then points.':'points, then minutes.')+'</div><div>Local lexical model, no external requests for inference. Names, minutes, stairs and pace are recognized.</div>';
 $('front').innerHTML='<table><tr><th>Walk</th><th>Loud</th><th>Points</th><th>Try budget</th></tr>'+r.frontier.map(v=>'<tr><td>'+v.mins+' min</td><td>'+v.hot+' min</td><td>'+v.cost+'</td><td><button data-t="'+v.mins+'">'+(r.pick?.path===v.path?'✓ ':'')+v.mins+' min</button></td></tr>').join('')+'</table>';
 for(const el of $('front').querySelectorAll('button'))el.onclick=()=>{$('limit').value=el.dataset.t;run()}
 }catch(e){$('plan').textContent='Route unavailable. '+e.message;draw(null);$('trace').replaceChildren();$('front').replaceChildren()}
 finally{busy=false;if(last){let q=last;last='';run(q)}}
}
$('dest').value='C';
for(let id of ['closed','limit','step','show','dest','peer'])$(id).onchange=()=>run();
$('limit').oninput=()=>{$('minutes').value=$('limit').value+' min'};
$('form').onsubmit=e=>{e.preventDefault();run($('query').value)};
$('rush').onclick=()=>run('fastest to cinema');$('calm').onclick=()=>run('quiet in 10 min');
$('reset').onclick=()=>{$('closed').value=-1;$('limit').value=10;$('peer').checked=$('step').checked=$('show').checked=false;$('query').value='';$('dest').value='C';run()};
sync();run();