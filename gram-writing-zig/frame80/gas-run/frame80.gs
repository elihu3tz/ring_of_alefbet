// SCH-K3 / FRAME80 / BOOLEAN FEEDBACK

const WIDTH = 80;
const N = 1;
const IDENT = 1 << N;

const PREFIXES = {
  "#CWD":  1 << 1,
  "#UTF":  1 << 2,
  "#RING": 1 << 3
};

const STATE = PropertiesService.getScriptProperties();

function completePrefix(prefix) {
  if (prefix === "#") return null;
  const matches = Object.keys(PREFIXES)
    .filter(key => key.startsWith(prefix));
  return matches.length === 1
    ? matches[0]
    : null;
}

function validateFrame(frame) {
  return (
    typeof frame === "string" &&
    frame.length === WIDTH &&
    /^[\x20-\x7E]{79}\n$/.test(frame) &&
    frame[0] === "#" &&
    frame.indexOf("#", 1) === -1
  );
}

function pardesYmlcTick() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return;
  try {
    const frame = STATE.getProperty("FRAME") || "";
    const A = STATE.getProperty("ARMED") === "1";
    const V = validateFrame(frame);
    const Q = STATE.getProperty("ACK") === "1";
    const token = V
      ? frame.split("|")[0].trim()
      : "";
    const prefix = completePrefix(token);
    const P = prefix !== null;
    const OUT = A && V && P && !Q;
    const Q_NEXT = Q || OUT;
    if (OUT) {
      const ident = PREFIXES[prefix];
      console.log(
        `CHNK|node|${ident}|trigger|${prefix}|T`
      );
      STATE.setProperty("LAST_IDENT", String(ident));
    }
    STATE.setProperties({
      ACK: Q_NEXT ? "1" : "0",
      OUT: OUT ? "1" : "0",
      UTC: new Date().toISOString()
    });
    console.log(JSON.stringify({
      A, V, P, Q, OUT, Q_NEXT
    }));
  } finally {
    lock.releaseLock();
  }
}

function armFrame() {
  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    const frame =
      "#CW|CWD_RESET".padEnd(79, " ") + "\n";
    STATE.setProperties({
      FRAME: frame,
      ARMED: "1",
      ACK: "0",
      OUT: "0"
    });
  } finally {
    lock.releaseLock();
  }
}

function installTrigger() {
  const exists = ScriptApp.getProjectTriggers()
    .some(t =>
      t.getHandlerFunction() === "pardesYmlcTick"
    );
  if (!exists) {
    ScriptApp.newTrigger("pardesYmlcTick")
      .timeBased()
      .everyMinutes(5)
      .create();
  }
}

function stopCircuit() {
  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    STATE.setProperty("ARMED", "0");
    STATE.setProperty("OUT", "0");
  } finally {
    lock.releaseLock();
  }
}
