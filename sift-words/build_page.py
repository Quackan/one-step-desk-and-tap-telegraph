import json,pathlib
MARKERS=[]
root=pathlib.Path(__file__).resolve().parent
template=r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>Sift Words</title>
<style>
*{box-sizing:border-box}body{background:#f6f5f0;color:#202925;font:16px/1.55 system-ui,sans-serif;margin:0}main{max-width:1030px;margin:auto;padding:3.5vw 5vw}header,nav{display:flex;align-items:center;justify-content:space-between;gap:12px}header{font:600 12px/1.3 monospace;letter-spacing:.07em;text-transform:uppercase;padding:12px 0 16px;border-bottom:1px solid #c4c8bf;color:#075451}h1{font:normal clamp(42px,7vw,78px)/1 Georgia;margin:35px 0 12px;letter-spacing:-.045em}p{max-width:70ch;margin:0 0 20px}section{display:grid;grid-template-columns:1.22fr 1fr;gap:30px;margin:32px 0}article{background:#e4edea;padding:28px;border-top:4px solid #075451}h2{font:normal 30px/1.15 Georgia;margin:12px 0 20px}small,label{font-size:14px;color:#36453f;font-weight:600}textarea{background:white;width:100%;min-height:246px;resize:vertical;padding:16px;margin:8px 0;border:1px solid #a7aba2;font:16px/1.55 Georgia;border-radius:4px}button{border:1px solid #075451;border-radius:4px;color:white;background:#075451;font:600 15px system-ui;padding:12px 20px;cursor:pointer}button+button{background:none;color:#075451}button:hover{filter:brightness(.82)}button:focus-visible,textarea:focus-visible{outline:3px solid #b87007;outline-offset:3px}#note{white-space:pre-line;overflow-wrap:anywhere}footer{border-top:1px solid #c4c8bf;font-size:14px;padding:16px 0;color:#49524a}footer b{color:#222} @media(max-width:680px){section{grid-template-columns:1fr}textarea{min-height:170px}main{padding:6vw}}
</style>
<main>
<header><span>Quackan &nbsp; / &nbsp; 06</span><span>Offline · no uploads</span></header>
<h1>Sift Words</h1><p>Find phrases associated with SpinBot rewrites. Compare them with the source before drawing a conclusion.</p>
<section><div><label for="draft">English paragraph · 60 or more letter tokens</label><textarea id="draft" autocomplete="off" spellcheck="false" placeholder="Paste plain text here"></textarea>
<nav><button id="check">Inspect phrases</button><button id="clear">Clear</button><small id="count">0 tokens</small></nav></div>
<article aria-live="polite"><small>EDITOR'S NOTE</small><h2 id="result">Before you start</h2><p id="note">Use a paragraph with its source nearby. This check is specific to SpinBot. It misses most SpinnerChief rewrites.</p></article></section>
<footer><b>Public benchmark</b> &nbsp; 2,928 of 2,944 SpinBot rewrites found. 19 of 1,643 originals flagged. Only 61 of 2,781 SpinnerChief rewrites found.<br>A flag cannot establish plagiarism. See README.md for data, error rates and limitations.</footer>
</main>
<script>
const model=__DATA__;
function assess(text){
const t=text.toLowerCase().match(/[a-z]{2,}/g)||[];
if(t.length<60)return ['Too little text','Use an English paragraph with 60 or more letter tokens.'];
const keys=new Set([...t,...t.slice(1).map((w,i)=>t[i]+' '+w)]);
const w=model.weights, hit=[...keys].filter(k=>Object.hasOwn(w,k));
if(!hit.length)return ['No matched evidence','Compare this paragraph with its source manually.'];
const score=+(hit.reduce((a,k)=>a+w[k],0)/Math.sqrt(t.length)).toFixed(6);
let cues=dir=>hit.filter(k=>dir*w[k]>0).sort((a,b)=>dir*(w[b]-w[a])||(a<b?-1:1)).slice(0,6).join(', ')||'none';
return [score>model.threshold?'Compare the source':'No flag','Score '+score.toFixed(3)+'   /   cutoff '+model.threshold.toFixed(3)+'\n\nRewrite cues\n'+cues(1)+'\n\nCounterevidence\n'+cues(-1)+'\n\nAsk about editing tools and check the cited text.'];
}
const el=id=>document.getElementById(id);
const input=el('draft');
const hint=el('note').textContent;
function reset(){el('result').textContent='Before you start';el('note').textContent=hint;el('count').textContent=(input.value.toLowerCase().match(/[a-z]{2,}/g)||[]).length+' tokens'}
input.oninput=reset;
el('clear').onclick=()=>{input.value='';reset();input.focus()};
el('check').onclick=()=>{const [title,body]=assess(input.value);el('result').textContent=title;el('note').textContent=body};
</script></html>"""
data=json.loads((root/'weights.json').read_text(encoding='utf8'))
doc=template.replace('__DATA__',json.dumps(data,separators=(',',':'))).replace('__MARKERS__',json.dumps(MARKERS))
(root/'Sift.html').write_text(doc,encoding='utf8')

