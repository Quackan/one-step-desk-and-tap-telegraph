const assert=require('node:assert/strict'),fs=require('fs'),{fit,near,plan,rows}=require('./engine.js')
const data=JSON.parse(fs.readFileSync(__dirname+'/index.html','utf8').match(/,demo=(\[.*\]);/)[1])
function simulate(){
let seed=302
const random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296),data=[]
for(let i=0;i<56;i++){
let profile=[[.5,.8,1,1.3,1.4,1.1],[1.3,1.2,1,.65,.48,.3],[.3,.45,.8,1.55,1.8,1.1],[.85,1,1,1,.85,.95]][i%4],rate=18+random()*33,f=.22+random()*.37
data.push(profile.flatMap(m=>[1-f,f].map(v=>Math.round(rate*m*v*(.82+.36*random()))))) }
return data
}
assert.deepEqual(simulate(),data)
let model=fit(data,[11,8,15,12,20,16],[3,18],7,5,[25,65])
assert.equal(model.best.a,2)
assert.equal(model.wins,4)
assert.equal(Math.round(model.now.area-model.best.area),256)
assert.deepEqual(model.errors.map(x=>x.toFixed(2)),['4.35','6.63'])
assert.throws(()=>rows('1,2,3'))
assert.throws(()=>rows('0,'.repeat(11)+'251'))
assert.throws(()=>rows('0,'.repeat(11)+'-1'))
assert.throws(()=>rows('0,'.repeat(11)+'=1'))
assert.deepEqual(rows(data.join('\n')),data)
assert.throws(()=>fit(data.slice(0,5),data[0].slice(0,6),[0,0],7,5,[25,65]))
assert.equal(fit(data,[150,150,150,150,150,150],[0,0],7,5,[25,65]).far,true)
let constant=data.map(r=>Array.from({length:4},()=>r.slice(4,6)).flat().concat(r.slice(4,6),r.slice(4,6)))
assert.equal(fit(constant,[0,0,0,0,0,0],[0,0],2,1,[25,65]).method,false)
let checks=0
for(let n=2;n<=20;n++)for(let cur=1;cur<n;cur++)for(let r of data){
 let y=r.slice(6),p=plan(y,[3,18],n,cur,[25,65])
 assert.equal(p.all.length,n-1)
 for(let z of p.all){
  let total=0
  for(let l=0;l<2;l++){
   let q=l?18:3,cap=l?Math.floor((n-z.a)*300/65):z.a*12
   for(let step=0;step<3;step++){
    let end=Math.max(0,q+y[step*2+l]-cap)
    assert.equal(z.line[step+1][l],end)
    total+=(end+q)*2.5
    q=end
   }
  }
  assert.equal(total,z.area);assert.ok(z.area>=p.best.area);checks++
 }
}
assert.equal(plan([0,0,0,0,0,0],[0,0],7,5,[25,65]).best.a,5)
console.log('All checks passed:',checks,'candidate plans',model.errors)