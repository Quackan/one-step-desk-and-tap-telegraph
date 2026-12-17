'use strict';
const $=x=>document.getElementById(x),ctx=document.createElement('canvas').getContext('2d');
function measure(s,n,b){ctx.font=(b?'bold ':'')+n+'px '+(b?'Georgia,serif':'Arial,sans-serif');return ctx.measureText(s).width}
let book=Press.example(),edit=0,single=false,proof,mem='foldline-draft-v1';
try{let x=JSON.parse(localStorage.getItem(mem));if(Press.valid(x))book=x}catch{}
function button(root,label,action){
 let b=document.createElement('button');b.type='button';b.innerText=label;b.onclick=action;$(root).append(b);return b;
}
const tabs=book.pages.map((p,i)=>button('pages',i+1,()=>select(i)));
const colors=Press.palettes.map(([name,a,b],i)=>{
 let s=button('swatches','',()=>{book.ink=i;render()});
 s.style.background='linear-gradient(120deg,'+a+' 55%,'+b+' 55%)';s.title=name;s.setAttribute('aria-label',name);return s
});
function select(i){
 edit=i;for(let k of ['head','body','art'])$(k).value=book.pages[i][k];
 $('paper').value=book.paper;$('title').textContent=i===0?'Front cover':i===7?'Back cover':'Page '+(i+1);
 render()
}
function render(){
 try{localStorage.setItem(mem,JSON.stringify(book));$('saved').textContent='Saved on this device'}catch{$('saved').textContent='Use Save draft to keep a copy'}
 proof=Press.proof(book,measure);
 $('out').innerHTML=proof.svg;
 $('size').textContent='@page {size: '+book.paper+' landscape; margin:0}';
 $('proof').classList.toggle('single',single);
 $('proof').innerHTML=single?Press.proof(book,measure,edit).svg:proof.svg;
 if(!single)Press.order.forEach((p,j)=>{
  let btn=button('proof','',()=>{select(p);$('head').focus({preventScroll:true})});
  btn.setAttribute('aria-pressed',p===edit);btn.setAttribute('aria-label','Edit page '+(p+1));
  btn.style.left=(j%4*25)+'%';btn.style.top=(j<4?0:50)+'%'
 });
 tabs.forEach((b,i)=>{b.classList.toggle('active',i===edit);b.setAttribute('aria-pressed',i===edit);b.setAttribute('aria-label','Page '+(i+1))});
 colors.forEach((b,i)=>b.setAttribute('aria-pressed',i===book.ink));
 for(let id of ['page','sheet']){let on=(id==='page')===single;$(id).classList.toggle('active',on);$(id).setAttribute('aria-pressed',on)}
 $('count').textContent=$('body').value.length+' / 340';
 let fail=proof.bad.length>0;
 $('status').textContent=fail?'Shorten text or remove art on page '+proof.bad.join(', ')+'.':'All eight panels fit.';
 $('status').classList.toggle('err',fail);$('print').disabled=$('svg').disabled=fail;
 if(fail)$('out').textContent=$('status').textContent;
}
for(let k of ['head','body','art'])$(k).oninput=()=>{book.pages[edit][k]=$(k).value;render()};
$('paper').onchange=()=>{book.paper=$('paper').value;render()};
$('page').onclick=()=>{single=true;render()};$('sheet').onclick=()=>{single=false;render()};
$('how').onclick=()=>$('help').showModal();
$('print').onclick=()=>{if(!proof.bad.length)window.print()};
function save(data,mime,ext){
 let link=document.createElement('a'),url=URL.createObjectURL(new Blob([data],{type:mime}));
 link.href=url;link.download='Foldline-'+book.paper+'.'+ext;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),6000)
}
$('save').onclick=()=>save(JSON.stringify(book,null,2),'application/json','json');
$('svg').onclick=()=>{if(!proof.bad.length)save(proof.svg,'image/svg+xml','svg')};
function replace(data){
 if(confirm('Replace the current booklet? Save a draft first if you want to keep it.')){book=data;single=false;select(0)}
}
$('clear').onclick=()=>replace({...book,pages:Array.from({length:8},()=>({head:'',body:'',art:'none'}))});
$('demo').onclick=()=>replace(Press.example());
$('load').onclick=()=>$('file').click();
$('file').onchange=async e=>{
 let f=e.target.files[0];if(!f)return;
 try{if(f.size>100000)throw Error();let d=JSON.parse(await f.text());if(!Press.valid(d))throw Error();replace(d)}
 catch{alert('Choose a Foldline JSON draft with eight pages. Your current booklet is unchanged.')}
 finally{e.target.value=''}
};
select(0);
