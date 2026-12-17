import json,pathlib
from review import MARKERS
root=pathlib.Path(__file__).resolve().parent
template=r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>Quiet Review</title>
<style>
*{box-sizing:border-box}body{background:#f6f5f0;color:#202925;font:16px/1.55 system-ui,sans-serif;margin:0}main{max-width:1030px;margin:auto;padding:3.5vw 5vw}header,nav{display:flex;align-items:center;justify-content:space-between;gap:12px}header{font:600 12px/1.3 monospace;letter-spacing:.07em;text-transform:uppercase;padding:12px 0 16px;border-bottom:1px solid #c4c8bf;color:#313e74}h1{font:normal clamp(42px,7vw,78px)/1 Georgia;margin:35px 0 12px;letter-spacing:-.045em}p{max-width:70ch;margin:0 0 20px}section{display:grid;grid-template-columns:1.22fr 1fr;gap:30px;margin:32px 0}article{background:#e7ebf5;padding:28px;border-top:4px solid #313e74}h2{font:normal 30px/1.15 Georgia;margin:12px 0 20px}small,label{font-size:14px;color:#36453f;font-weight:600}textarea{background:white;width:100%;min-height:246px;resize:vertical;padding:16px;margin:8px 0;border:1px solid #a7aba2;font:16px/1.55 Georgia;border-radius:4px}button{border:1px solid #313e74;border-radius:4px;color:white;background:#313e74;font:600 15px system-ui;padding:12px 20px;cursor:pointer}button+button{background:none;color:#313e74}button:hover{filter:brightness(.82)}button:focus-visible,textarea:focus-visible{outline:3px solid #b87007;outline-offset:3px}#note{white-space:pre-line;overflow-wrap:anywhere}footer{border-top:1px solid #c4c8bf;font-size:14px;padding:16px 0;color:#49524a}footer b{color:#222} @media(max-width:680px){section{grid-template-columns:1fr}textarea{min-height:170px}main{padding:6vw}}
</style>
<main>
<header><span>Quackan &nbsp; / &nbsp; 07</span><span>Offline · no uploads</span></header>
<h1>Quiet Review</h1><p>Compare an abstract with human reference texts of similar length. Use the result to review an AI disclosure with a second reader.</p>
<section><div><label for="draft">English abstract · 50 to 500 letter tokens</label><textarea id="draft" autocomplete="off" spellcheck="false" placeholder="Paste plain text here"></textarea>
<nav><button id="check">Check disclosure</button><button id="clear">Clear</button><small id="count">0 tokens</small></nav></div>
<article aria-live="polite"><small>EDITOR'S NOTE</small><h2 id="result">Before you start</h2><p id="note">Ask every author the same disclosure question. Human writing can also receive a flag. Never penalize an author based on this result.</p></article></section>
<footer><b>Public benchmark</b> &nbsp; 12 of 1,969 human abstracts flagged. 1,600 of 1,963 GPT-3.5 abstracts detected.<br>The evidence covers one older model. See README.md for data, error rates and limitations.</footer>
</main>
<script>
const model=__DATA__;
function assess(text){
const s=text.trim().toLowerCase().replace(/\s+/g,' '),t=s.match(/[a-z]+/g)||[],n=t.length;
if(n<50||n>500)return ['Outside scope','Use 50 to 500 English letter tokens. Do not score full papers.'];
const band=n<150?'50-149':n<250?'150-249':'250-500',count=new Map;
for(const k of t)count.set(k,(count.get(k)||0)+1);
const sentences=s.split(/[.!?] +/).map(x=>x.trim()).filter(Boolean),ns=sentences.map(x=>x.split(' ').length),avg=ns.reduce((p,q)=>p+q,0)/ns.length;
const x=__MARKERS__.map(k=>100*(count.get(k)||0)/n);
for(const c of ',:%(-/;')x.push(100*(s.split(c).length-1)/n);
x.push(count.size/n,avg,Math.sqrt(ns.reduce((a,m)=>a+(m-avg)**2,0)/ns.length),new Set(sentences.map(v=>v.split(' ')[0])).size/ns.length,t.filter(k=>k.length>=9).length/n,t.filter(k=>k.endsWith('ing')).length/n,t.filter(k=>k.endsWith('ed')).length/n);
const v=+x.reduce((z,a,i)=>z+model.beta[i]*Math.max(-4,Math.min(4,(a-model.mu[i])/model.scale[i])),model.intercept).toFixed(6);
const ref=model.calibration[band],rank=(1+ref.filter(a=>a>=v).length)/(1+ref.length);
return [rank<=.01?'Review disclosure':'No flag','Human reference tail fraction  '+(100*rank).toFixed(2)+'%\n'+ref.length+' reference texts, '+band+' tokens.\n\nThis rank is not an AI probability. The review threshold is 1%.\n\nCheck the author’s statement with a second reader. Allow a correction. Never use the flag for automatic rejection.'];
}
const el=id=>document.getElementById(id);
const input=el('draft');
const hint=el('note').textContent;
function reset(){el('result').textContent='Before you start';el('note').textContent=hint;el('count').textContent=(input.value.toLowerCase().match(/[a-z]+/g)||[]).length+' tokens'}
input.oninput=reset;
el('clear').onclick=()=>{input.value='';reset();input.focus()};
el('check').onclick=()=>{const [title,body]=assess(input.value);el('result').textContent=title;el('note').textContent=body};
</script></html>"""
data=json.loads((root/'model.json').read_text(encoding='utf8'))
doc=template.replace('__DATA__',json.dumps(data,separators=(',',':'))).replace('__MARKERS__',json.dumps(MARKERS))
(root/'Review.html').write_text(doc,encoding='utf8')

