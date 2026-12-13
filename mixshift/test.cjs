const assert=require('node:assert/strict'),fs=require('fs'),nodes={};
global.document={getElementById:k=>nodes[k]??={querySelectorAll:()=>[]}};
eval(fs.readFileSync(__dirname+'/index.html','utf8').split('<script>')[1].split('</script>')[0]+ `
for(const c of cases){
 const diff=x=>rate(c,0,x)-rate(c,1,x);
 const observed=rate(c,0,c[5][0])-rate(c,1,c[5][1]);
 for(let x=0;x<=100;x++)assert(diff(x)*observed<0);
}
for(let a=0;a<=100;a++)for(let b=0;b<=100;b++){
 const x=rate(cases[0],0,a),y=rate(cases[0],1,b);
 assert(Math.abs(x-(60+.3*a))<1e-10);assert(Math.abs(y-(50+.3*b))<1e-10);
}
predict(1);assert.equal(step,1);jump(2);move(0,90);equal();assert.deepEqual(mix,[50,50]);jump(3);
for(scene=0;scene<=1;scene++){render();for(let i=0;i<3;i++){answer(i);assert.equal($('result').innerHTML.includes('Correct.'),i===1-scene)}}
$('reset').onclick();assert.equal(step,0);assert.equal(scene,0);console.log('Passed 10201 mix pairs, 303 equal-weight comparisons, both transfer cases and reset.')
`)

