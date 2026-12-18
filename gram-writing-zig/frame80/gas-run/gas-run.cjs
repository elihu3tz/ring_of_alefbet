// Runs frame80.gs in local stand-ins for Apps Script and writes run.log-style output:
// a "--- step" header, the step's own console lines, then STATE after it.
const fs = require("fs"), vm = require("vm");
const props = {}, triggers = [];
const ctx = {
  console,
  PropertiesService: { getScriptProperties: () => ({
    getProperty: k => (k in props ? props[k] : null),
    setProperty: (k, v) => { props[k] = String(v); },
    setProperties: o => { for (const k in o) props[k] = String(o[k]); } }) },
  LockService: { getScriptLock: () => ({ tryLock: () => true, waitLock: () => {}, releaseLock: () => {} }) },
  ScriptApp: {
    getProjectTriggers: () => triggers,
    newTrigger: h => ({ timeBased: () => ({ everyMinutes: m => ({ create: () => {
      triggers.push({ getHandlerFunction: () => h });
      console.log(`TRIGGER_CREATED ${h} every ${m}m`); } }) }) }) },
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[2] || "frame80.gs", "utf8"), ctx);
const call = f => vm.runInContext(`${f}()`, ctx);
const state = () => {
  const o = {};
  for (const k of ["ARMED", "ACK", "OUT", "LAST_IDENT"]) if (k in props) o[k] = props[k];
  o.frameLen = (props.FRAME || "").length;
  console.log("STATE " + JSON.stringify(o));
};
const step = (title, fns, showState = true) => {
  console.log(`--- ${title}`);
  fns.forEach(call);
  if (showState) state();
};
step("tick before arm", ["pardesYmlcTick"]);
console.log("--- installTrigger x2"); call("installTrigger"); call("installTrigger"); console.log(`triggers ${triggers.length}`);
step("armFrame", ["armFrame"]);
step("tick 1", ["pardesYmlcTick"]);
step("tick 2", ["pardesYmlcTick"]);
step("stopCircuit", ["stopCircuit"]);
step("tick 3", ["pardesYmlcTick"]);
console.log("--- completePrefix");
for (const p of ["#", "#C", "#CW", "#CWD", "#U", "#R", "#X", ""]) {
  const r = vm.runInContext(`completePrefix(${JSON.stringify(p)})`, ctx);
  console.log(`${JSON.stringify(p)} -> ${r === null ? "null" : r}`);
}
console.log("exit 0");
