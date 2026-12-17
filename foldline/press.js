'use strict';
// Page indices start at zero. Use the same marks in previews, downloads and print.
const Press=(()=>{
 const palettes=[['Tide','#152d52','#d9441d','#fff8e8'],['Pine','#113e36','#bd4122','#fff5dc'],['Plum','#472844','#c13350','#fff2e5'],['Mono','#171717','#444444','#ffffff']];
 const art=['sun','wave','star','gate','none'];
 const order=[4,3,2,1,5,6,7,0];
 const esc=s=>s.replace(/[<>&"']/g,x=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&apos;'}[x])).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'');
 const example=()=>({paper:'A4',ink:0,pages:[
 ['A walk at dusk','Eight minutes beside the lake','sun'],
 ['Start close','Pause at a doorway. Look for the last patch of sunlight on the wall.','gate'],
 ['Listen','Name one sound behind you and one sound ahead. Walk toward the quieter one.','wave'],
 ['Look up','Find a gap between two rooftops. How much sky fits inside it?','star'],
 ['Follow a line','Choose a reflection on the water. Follow it until the next ripple breaks it.','wave'],
 ['Wait','Watch a window until a light comes on. Who got home first?','gate'],
 ['Turn back','Find a familiar corner from a new direction. What has changed since you left?','sun'],
 ['After dark','Pass this walk to someone who knows a different way home.','star']
 ].map(([head,body,art])=>({head,body,art}))});
 const valid=d=>d&&['A4','Letter'].includes(d.paper)&&Number.isInteger(d.ink)&&!!palettes[d.ink]&&Array.isArray(d.pages)&&d.pages.length===8&&d.pages.every(p=>p&&typeof p.head==='string'&&p.head.length<=65&&typeof p.body==='string'&&p.body.length<=340&&art.includes(p.art));
 function wrap(s,max,measure){
  if(!s)return [];
  let out=[];
  for(const para of s.split('\n')){
   let row='';
   for(let word of para.trim().split(/\s+/)){
    if(row&&measure(row+' '+word)>max){out.push(row);row=''}
    if(measure(word)>max){
     for(let ch of word){if(row&&measure(row+ch)>max){out.push(row);row=''}row+=ch}
    }else row+=(row?' ':'')+word;
   }out.push(row);
  }return out
 }
 function artmark(k,x,y,w,h,a,b){
  if(k==='none')return '';
  const paths=[];
  if(k==='sun'){
   paths.push('<circle cx="100" cy="53" r="46" fill="'+b+'"/>');
   for(let i=0;i<8;i++){let yy=57+i*7;paths.push('<path d="M2 '+yy+' Q38 '+(yy-14)+' 99 '+yy+' T198 '+(yy-5)+'" fill="none" stroke="'+a+'" stroke-width="'+(6-i*.5)+'"/>')}
  }else if(k==='wave'){
   for(let i=0;i<8;i++)paths.push('<ellipse cx="100" cy="59" rx="'+(11+i*12)+'" ry="'+(5+i*7)+'" stroke="'+(i==3?b:a)+'" fill="none" stroke-width="3"/>')
  }else if(k==='gate'){
   for(let i=0;i<6;i++){const l=32+i*10,r=68-i*10;paths.push('<path d="M'+l+' 115 V73 A'+r+' '+r+' 0 0 1 '+(200-l)+' 73 V115" stroke="'+(i===4?b:a)+'" stroke-width="6" fill="none"/>')}
  }else{
   for(let i=0;i<16;i++)paths.push('<path d="M100 1 L107 60 L93 60Z" fill="'+(i%4?b:a)+'" transform="rotate('+22.5*i+' 100 60)"/>')
  }
  return '<svg x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" viewBox="0 0 200 120">'+paths.join('')+'</svg>'
 }
 function proof(d,measure,selected=null){
  if(!valid(d))throw Error('Invalid draft');
  const letter=d.paper==='Letter',H=letter?371:339.394,W=240, [_,ink,accent,paper]=palettes[d.ink],bad=[];
  function panel(i){
   let p=d.pages[i],invert=i===0||i===4,fg=invert?paper:ink,bg=invert?ink:paper;
   const has=p.art!=='none',max=192;
   let title,body,hsize,bsize,top=48,bottom=H-(has?134:31),end;
   for(let j=0;j<=8;j++){
    hsize=(i===0?36:28)-j*1.45;bsize=16-j*.47;
    title=wrap(p.head,max,s=>measure(s,hsize,true));
    body=wrap(p.body,max,s=>measure(s,bsize,false));
    end=top+title.length*hsize*1.06+(title.length?10:0)+body.length*bsize*1.29;
    if(end<=bottom)break;
   }
   if(end>bottom)bad.push(i+1);
   let y=top;
   function lines(arr,size,bold){
    let out='';
    for(let row of arr){y+=size*(bold?1.06:1.29);
      if(y<=bottom+1)out+='<text x="22" y="'+y+'" font-size="'+size+'" font-family="'+(bold?'Georgia,serif':'Arial,sans-serif')+'" font-weight="'+(bold?'bold':'normal')+'" fill="'+fg+'">'+esc(row)+'</text>';
    }return out
   }
   let bodySvg=lines(title,hsize,true);if(title.length)y+=10;bodySvg+=lines(body,bsize,false);
   return '<rect width="240" height="'+H+'" fill="'+bg+'"/><path d="M22 33H185" stroke="'+fg+'" stroke-width="1.2"/><text x="217" y="37" font-family="monospace" font-size="12" text-anchor="end" fill="'+fg+'">0'+(i+1)+'</text>'+bodySvg+artmark(p.art,20,H-127,200,105,fg,accent)
  }
  let single=Number.isInteger(selected),content=single?panel(selected):order.map((i,j)=>'<g transform="translate('+((j%4)*W)+' '+(j<4?0:H)+')'+(j<4?' rotate(180 120 '+H/2+')':'')+'">'+panel(i)+'</g>').join('');
  if(!single){
   for(let color of [paper,ink])content+='<path fill="none" stroke="'+color+'" stroke-width="'+(color===paper?2:1)+'" stroke-dasharray="5 6" d="M240 0V'+H*2+'M480 0V'+H*2+'M720 0V'+H*2+'M0 '+H+'h240M720 '+H+'h240"/>';
   content+='<path fill="none" stroke="'+accent+'" stroke-width="2.8" d="M240 '+H+'H720"/>';
   for(let x of [240,720])content+='<circle cx="'+x+'" cy="'+H+'" r="4" fill="'+accent+'"/>'
  }
  let dims=single?'':letter?'width="11in" height="8.5in"':'width="297mm" height="210mm"';
  return {svg:'<svg xmlns="http://www.w3.org/2000/svg" '+dims+' viewBox="0 0 '+(single?W:W*4)+' '+(single?H:2*H)+'">'+content+'</svg>',bad:bad.sort((a,b)=>a-b)}
 }
 return {proof,example,valid,wrap,palettes,order}
})();
if(typeof module!=='undefined')module.exports=Press;
