// source .js: jsonl in -> jsonl out, "inkbox contact get" on tel:/// (namespace @elihu3tz, env .els)
const fs = require('fs');
const addr = {};
for (const l of fs.readFileSync(__dirname + '/addr.cells', 'utf8').split(/\r?\n/)) {
  const m = l.match(/^(tel:\/\/\/\S+) addr=([01]{8})\|hex=([0-9A-F]{2})\|dec=(\d+)/);
  if (m) addr[m[1]] = { addr: m[2], hex: m[3], dec: +m[4] };
}
const ink = JSON.parse(fs.readFileSync(__dirname + '/inkbox.jsonl', 'utf8').trim());
for (const l of fs.readFileSync(__dirname + '/requests.jsonl', 'utf8').split('\n')) {
  if (!l) continue;
  const q = JSON.parse(l), a = addr[q.uri];
  process.stdout.write(`{"uri":"${q.uri}","operation":"${q.operation}","addr":"${a.addr}","hex":"${a.hex}","dec":${a.dec},"contacts":${ink.contacts},"contact_id":null}\n`);
}
