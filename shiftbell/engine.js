// Six 5-minute samples per lane. First three observed, last three targets.
function rows(text,cols=12){
 let lines=text.trim().split(/\r?\n/)
 if(lines.length>300)throw Error("Limit the history to 300 events.")
 return lines.map((line,i)=>{
 let cells=line.split(',').map(s=>s.trim())
 if(cells.length!==cols||cells.some(s=>!/^\d{1,3}$/.test(s)||+s>250))throw Error("Row "+(i+1)+" needs "+cols+" whole counts from 0 to 250.")
 return cells.map(Number)
 })
}
function near(h,x,k=5){
 let top=h.map((r,i)=>({i,d:x.reduce((v,n,j)=>v+(Math.sqrt(n)-Math.sqrt(r[j]))**2,0),y:r.slice(6)})).sort((a,b)=>a.d-b.d||a.i-b.i).slice(0,k)
 let w=top.map(r=>1/(0.35+r.d)),sum=w.reduce((a,b)=>a+b,0)
 let y=x.map((_,j)=>top.reduce((n,r,i)=>n+w[i]*r.y[j]/sum,0))
 return {top,y}
}
function testset(h){
 let loss=[0,0],n=0
 h.forEach((r,i)=>{
 let x=r.slice(0,6),pred=near(h.filter((_,j)=>j!==i),x).y
 pred.forEach((v,j)=>{loss[0]+=Math.abs(v-r[6+j]);loss[1]+=Math.abs(x[4+j%2]-r[6+j]);n++})
 })
 return loss.map(v=>v/n)
}
function plan(y,back,N,current,service){
 let all=[]
 for(let a=1;a<N;a++){
 let q=back.slice(),area=0,peak=0,line=[q.slice()]
 for(let j=0;j<3;j++){
 let before=q;q=q.map((v,i)=>Math.max(0,v+y[j*2+i]-Math.floor(300*(i?N-a:a)/service[i])))
 area+=2.5*(before[0]+before[1]+q[0]+q[1]);peak=Math.max(peak,...q);line.push(q.slice())
 }
 all.push({a,line,area,peak,left:q[0]+q[1],move:Math.abs(a-current)})
 }
 all.sort((u,v)=>u.area-v.area||u.left-v.left||u.move-v.move||u.a-v.a)
 return {all,best:all[0],now:all.find(r=>r.a===current)}
}
function fit(history,x,back,N,cur,service){
 if(history.length<6)throw Error("Add at least six events to compare five neighbors.")
 let errors=testset(history),model=near(history,x),method=errors[0]<errors[1],far=model.top[0].d>6
 let y=method?model.y:[...x.slice(4),...x.slice(4),...x.slice(4)]
 let p=plan(y,back,N,cur,service)
 let stress=model.top.map(r=>plan(r.y,back,N,cur,service))
 let wins=stress.filter(s=>s.all.find(r=>r.a===p.best.a).area+1e-8<s.now.area).length
 return {...p,wins,errors,model,method,far,y}
}
if(typeof module!=='undefined')module.exports={fit,rows,plan,near,testset};
