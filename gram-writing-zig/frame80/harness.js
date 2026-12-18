// Local mocks of Apps Script services; the user's code is loaded unchanged.
const fs=require('fs'),vm=require('vm');
const store={}; const triggers=[];
const ctx={console,Date,JSON,String,Object,
 PropertiesService:{getScriptProperties:()=>({getProperty:k=>k in store?store[k]:null,setProperty:(k,v)=>{store[k]=String(v)},setProperties:o=>{for(const k in o)store[k]=String(o[k])}})},
 LockService:{getScriptLock:()=>({tryLock:()=>true,waitLock:()=>{},releaseLock:()=>{}})},
 ScriptApp:{getProjectTriggers:()=>triggers,newTrigger:h=>({timeBased:()=>({everyMinutes:m=>({create:()=>{triggers.push({getHandlerFunction:()=>h,m});console.log(`TRIGGER_CREATED ${h} every ${m}m`)}})})})}};
vm.createContext(ctx); vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),ctx);
const st=()=>console.log('STATE',JSON.stringify({ARMED:store.ARMED,ACK:store.ACK,OUT:store.OUT,LAST_IDENT:store.LAST_IDENT,frameLen:(store.FRAME||'').length}));
console.log('--- tick before arm'); ctx.pardesYmlcTick(); st();
console.log('--- installTrigger x2'); ctx.installTrigger(); ctx.installTrigger(); console.log('triggers',triggers.length);
console.log('--- armFrame'); ctx.armFrame(); st();
console.log('--- tick 1'); ctx.pardesYmlcTick(); st();
console.log('--- tick 2'); ctx.pardesYmlcTick(); st();
console.log('--- stopCircuit'); ctx.stopCircuit(); st();
console.log('--- tick 3'); ctx.pardesYmlcTick(); st();
console.log('--- completePrefix');
for(const p of ['#','#C','#CW','#CWD','#U','#R','#X','']) console.log(JSON.stringify(p),'->',ctx.completePrefix(p));
