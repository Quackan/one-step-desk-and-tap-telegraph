const assert=require('node:assert/strict'),P=require('./press.js');
const width=(s,n)=>Array.from(s).length*n*.54;
for(const paper of ['A4','Letter']){
 let d=P.example();d.paper=paper;let ans=P.proof(d,width);
 assert.deepEqual(ans.bad,[]);assert.equal((ans.svg.match(/rotate\(180 120 /g)||[]).length,4);
 assert.deepEqual(Array.from(ans.svg.matchAll(/>0([1-8])<\/text>/g),x=>+x[1]),[5,4,3,2,6,7,8,1]);
 for(let p=0;p<8;p++)assert.ok(P.proof(d,width,p).svg.includes('>0'+(p+1)+'</text>'));
 assert.match(ans.svg,/H720/);
 d.pages[3].head='<script>&';assert.ok(P.proof(d,width).svg.includes('&lt;script&gt;&amp;'));
 d.pages[6].body='m'.repeat(340);assert.deepEqual(P.proof(d,width).bad,[7]);
 d.pages[6].body='xin chào';assert.deepEqual(P.proof(d,width).bad,[]);
 d.pages[4].art='arbitrary';assert.ok(!P.valid(d));
 d=P.example();d.pages.pop();assert.ok(!P.valid(d));
}
console.log('A4 and Letter checks passed');
