// Unit tests use a minimal fake DOM; actual rendering is checked in the browser.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const root=path.resolve(__dirname,'../..');
const source=fs.readFileSync(path.join(root,'dist/app.js'),'utf8');
const modelSource=source.slice(source.indexOf('const models='),source.indexOf('const tasks='));
const adapterSource=source.slice(source.indexOf('function adaptRoute('),source.indexOf('function renderChats('));
const sendSource=source.slice(source.indexOf('function resetRun('),source.indexOf('function openRoute('));
const nodes=new Map();
function $(key){if(!nodes.has(key))nodes.set(key,{value:'',textContent:'',innerHTML:'',classList:{add(){},remove(){},contains(){return true;}},setAttribute(){},insertAdjacentHTML(){},remove(){},focus(){},scrollIntoView(){}});return nodes.get(key);}
const sandbox={$,AbortController,TypeError,console,document:{body:{classList:{contains(){return true;}}}},setTimeout,clearTimeout,uid:()=>Math.random().toString(),renderMessages(){},renderChats(){},persist(){},syncPlaceholder(){}};
vm.createContext(sandbox);
vm.runInContext(modelSource+'\nlet enabled=new Set(models.filter(m=>["astra","sol"].includes(m.id)).map(m=>m.id)),selectedModel="auto",running=null,activeChat=null,conversations=[];const responses=Array(8).fill("sample");\n'+adapterSource+sendSource,sandbox);
const registry=JSON.parse(fs.readFileSync(path.join(root,'backend/data/catalog_registry.json')));
const models=vm.runInContext('models',sandbox);
for(const m of models){const p=registry.models.find(p=>p.id===m.id);assert.equal(p.input_usd_per_million,m.input);assert.equal(p.output_usd_per_million,m.output);assert.equal(p.context_tokens,m.context*1000);assert.equal(p.origin,m.origin);assert.equal(p.task_fit.summarization,m.fit[0]);}
const decision={status:'selected',effective_task:'summarization',selected_model:'sol',explanation:'Backend explanation',answer:'Actual API answer',execution:{model:'gpt-5.4-mini-2026-03-17'},selection:{connected_execution:true,estimated_input_tokens:111,reserved_output_tokens:500,candidates:[{id:'sol',eligible:true,reasons:[],estimated_cost_usd:'0.008444',modeled_latency_seconds:'13',task_fit:99,score:'91.5',rank:1}]}};
sandbox.decision=decision;
assert.equal(vm.runInContext('adaptRoute(decision,{}).task',sandbox),7);
assert.equal(vm.runInContext('adaptRoute(decision,{}).winner.cost',sandbox),.008444);
assert.throws(()=>vm.runInContext('adaptRoute({status:"needs_clarification",explanation:"Clarify"},{})',sandbox),/Clarify/);
$('[name=priority]:checked').value='economy';$('#budget').value='10';$('#region-setting').value='china';$('#prompt').value='Summarize this article.';
let submitted;
sandbox.fetch=async(url,options)=>{submitted={url,...JSON.parse(options.body)};return{ok:true,json:async()=>decision};};
(async()=>{
 await vm.runInContext('sendMessage({preventDefault(){}})',sandbox);
 assert.equal(submitted.url,'/ui/route');assert.equal(submitted.priority,'economy');assert.equal(submitted.constraints.budget_usd,.01);assert.equal(submitted.constraints.origin_preference,'china');assert.equal(submitted.constraints.allowed_models.length,2);assert.equal(submitted.constraints.manual_model,null);
 assert.equal(vm.runInContext('conversations[0].messages.length',sandbox),2);
 assert.equal($('#prompt').value,'');assert.equal(vm.runInContext('conversations[0].messages[1].text',sandbox),'Actual API answer');
 // A stopped request may finish late, but must not append a stale answer.
 $('#prompt').value='Keep this request';let resolve;
 sandbox.fetch=()=>new Promise(r=>{resolve=r;});
 const pending=vm.runInContext('sendMessage({preventDefault(){}})',sandbox);
 vm.runInContext('cancelRun()',sandbox);
 resolve({ok:true,json:async()=>decision});await pending;
 assert.equal(vm.runInContext('conversations[0].messages.length',sandbox),2);assert.equal($('#prompt').value,'Keep this request');
 // Errors preserve input and never invent a local selection.
 sandbox.fetch=async()=>{throw new TypeError('offline');};
 await vm.runInContext('sendMessage({preventDefault(){}})',sandbox);
 assert.equal($('#prompt').value,'Keep this request');assert.equal(vm.runInContext('conversations[0].messages.length',sandbox),2);
 assert.match($('#form-error').textContent,/local router/);
 console.log('Frontend adapter, catalog parity, controls, cancellation and network-error checks passed.');
})().catch(error=>{console.error(error);process.exitCode=1;});
