import {Engine} from './runtime/engine.js';
import {state} from './route.js';
export class Venue extends Engine {
 async _compile(...p){
  const built=await super._compile(...p);
  if(built.llm.baseUrl==='browser://hushways')built.llm.chat=opts=>local({...opts,network:built.network});
  return built;
 }
}
// Domain-specific intent routing. No free-form generation or hosted inference.
async function local({network,messages,tools,onContentDelta,signal}){
 signal?.throwIfAborted();
 const last=messages.at(-1),names=tools.map(t=>t.function.name),text=messages.findLast(m=>m.role==='user').content;
 let toolCalls=[],content='';
 if(network.name==='rest'){
   const notes=network.config.metadata.stops;
   const found=[...text].filter(id=>Object.hasOwn(notes,id)).map(id=>notes[id]);
   content='Pavilion guide · '+(found.join(' / ')||'No listed rest stops on this route.');
 }else if(last.role==='tool'){
   if(!state.last||/failed|invalid arguments/i.test(String(last.content)))throw Error('No verified route result. Please retry.');
   const partner=names.find(n=>n!=='navigator'&&n.startsWith('Quackan_'));
   if(last.name==='navigator'&&state.peer&&partner&&state.last.pick){
     toolCalls=[{id:'call_rest',type:'function',function:{name:partner,arguments:JSON.stringify({request:state.last.pick.path})}}];
   }else{
     content=state.last.answer;
     if(last.name===partner)content+=' '+(last.content.includes('Pavilion guide')?(last.content.startsWith('{')?JSON.parse(last.content).text:last.content):'No rest guide loaded. Local directions are unchanged.');
   }
 }else if(!/walk|way|step|sta[i]|minute|min|fast|quiet|wheel|studio|cinema|film|garden|arena|tea room|pier|quick|movie|short|route|stroller|accessible/i.test(text)){
   content='Try “Step-free to the cinema in 8 minutes” or choose a destination on the map.';
 }else{
   const name=names.find(n=>n==='navigator'||n==='website_compare_walks');
   if(!name)throw Error('Unsupported tool scope: '+names.join(','));
   toolCalls=[{id:'call_'+name,type:'function',function:{name,arguments:JSON.stringify({request:text})}}]
 }
 if(content)onContentDelta?.(content);
 return {content,toolCalls,finishReason:content?'stop':'tool_calls',usage:null,model:'hushways-lexical-v1'}
}
export async function plan(base,request){
 if(!request.trim()||request.length>220)throw Error('Use 1–220 characters.');
 const engine=new Venue({originUrl:base});engine.onConsent=async info=>confirm('Load the festival rest guide from https://raw.githubusercontent.com? Only public files are downloaded. Your request and route stay here.')?'allow':'decline';
 await engine.loadTop();
 state.last=null;
 const res=await engine.runTurn(request);
 return {answer:res.text,data:state.last,trace:engine.trace.events.filter(e=>e.phase==='start').map(e=>[e.kind,e.agent||e.tool||''])}
}