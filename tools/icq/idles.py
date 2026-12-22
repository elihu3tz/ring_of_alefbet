#!/usr/bin/env python3
"""idles.py — the letters as an ICQ buddy list, built from Node.jl's own config.

Reads the OSCAR constants straight out of Node.jl (FLAP_CHANNELS, SNAC_SERVICES,
USER_STATUSES, hexyFormat, and the new `idle` record), and a session snapshot
(JSON from list_sessions). For each letter it emits:
  - an ICQ status (ONLINE / AWAY / OCCUPIED / OFFLINE) and
  - the OSCAR "set idle time" frame Node.jl's `idle` describes:
    FLAP (0x2A, channel, seq, len) + SNAC (family, subtype, flags, reqid)
    + idle seconds as `bytes` bytes, `byteOrder`.
Nothing is sent anywhere; it only prints. Idle seconds come from the snapshot
(snapshot time - the session's last finished turn, from last_turns.json);
no snapshot time or no recorded turn -> U. updated_at is not used: a
queued message bumps it without the letter running.
"""
import json, re, sys
from datetime import datetime

LETTERS = "א ב ג ד ה ו ז ח ט י כ ל מ נ ס ע פ צ ק ר ש ת".split()
CODES = [0xE0, 0xE1, 0xE2, 0xE3, 0xE4, 0xE5, 0xE6, 0xE7, 0xE8, 0xE9, 0xEB, 0xEC,
         0xEE, 0xF0, 0xF1, 0xF2, 0xF4, 0xF6, 0xF7, 0xF8, 0xF9, 0xFA]   # ring-ids.yml


def record(src, name):
    m = re.search(r"let %s =\s*\{(.*?)\}" % name, src, re.S)
    if not m:
        raise SystemExit("Node.jl: no record " + name)
    out = {}
    for k, v in re.findall(r"(\w+)\s*=\s*([^,\n}]+)", m.group(1)):
        v = v.strip()
        if re.fullmatch(r"-?\d+", v):
            out[k] = int(v)
        elif v.startswith('"'):
            out[k] = v.strip('"')
        else:                                   # a reference like FLAP_CHANNELS.SNAC
            out[k] = v
    return out


def resolve(v, env):
    if isinstance(v, str) and "." in v and v.split(".")[0] in env:
        rec, key = v.split(".", 1)
        return env[rec][key]
    return v


def status_of(sess, S):
    st, conn = sess.get("session_status", ""), sess.get("connection_status", "")
    if conn == "disconnected":
        return "OFFLINE", S["OFFLINE"]
    if st.endswith("RUNNING"):
        return "ONLINE", S["ONLINE"]
    if st.endswith("REQUIRES_ACTION"):
        return "OCCUPIED", S["OCCUPIED"]
    if st.endswith("IDLE"):
        return "AWAY", S["AWAY"]
    return "OFFLINE", S["OFFLINE"]


def hexy(b, fmt):
    h = b.hex().upper() if fmt.get("caps") == "upper" else b.hex()
    g = int(fmt.get("groupSpacing", 0) or 0)
    return " ".join(h[i:i + 2 * g] for i in range(0, len(h), 2 * g)) if g else h


def frame(idle, seconds, seq, reqid):
    order = "big" if idle["byteOrder"].startswith("big") else "little"
    body = (idle["service"].to_bytes(2, "big") + idle["subtype"].to_bytes(2, "big")
            + idle["flags"].to_bytes(2, "big") + reqid.to_bytes(4, "big")
            + seconds.to_bytes(idle["bytes"], order))
    return bytes([0x2A, idle["channel"]]) + seq.to_bytes(2, "big") + len(body).to_bytes(2, "big") + body


def main(node_path, sessions_path, snapshot_utc=None, turns_path=None):
    src = open(node_path, encoding="utf-8").read()
    env = {n: record(src, n) for n in ("FLAP_CHANNELS", "SNAC_SERVICES", "USER_STATUSES")}
    env["NO_FLAGS"] = int(re.search(r"let NO_FLAGS = (\d+)", src).group(1))
    fmt = record(src, "hexyFormat")
    idle = {k: (env["NO_FLAGS"] if v == "NO_FLAGS" else resolve(v, env))
            for k, v in record(src, "idle").items()}
    sessions = json.load(open(sessions_path, encoding="utf-8"))
    turns = json.load(open(turns_path, encoding="utf-8")) if turns_path else {}
    now = datetime.fromisoformat(snapshot_utc.replace("Z", "+00:00")) if snapshot_utc else None
    by_letter = {}
    for s in sessions:
        m = re.match(r"A([א-ת])\s·", s.get("title", ""))
        if m and not s.get("session_status", "").endswith("ARCHIVED"):
            by_letter.setdefault(m.group(1), []).append(s)
    rows = []
    for i, (L, code) in enumerate(zip(LETTERS, CODES)):
        ss = sorted(by_letter.get(L, []), key=lambda s: s["updated_at"], reverse=True)
        if not ss:
            rows.append(f"CHNK|icq|{L}|{code:02X}|OFFLINE|{env['USER_STATUSES']['OFFLINE']}|no session|idle=U|frame=U")
            continue
        s = ss[0]
        name, val = status_of(s, env["USER_STATUSES"])
        last = turns.get(s["id"])
        if now is None or last is None:
            secs, fr = "U", "U"
        else:
            upd = datetime.fromisoformat(last.replace("Z", "+00:00"))
            secs = max(0, int((now - upd).total_seconds()))
            if name == "ONLINE":
                secs = idle["active"]
            fr = hexy(frame(idle, secs, seq=i + 1, reqid=code), fmt)
        rows.append(f"CHNK|icq|{L}|{code:02X}|{name}|{val}|{s['id']}|idle={secs}|frame={fr}"
                    + (f"|+{len(ss) - 1} more" if len(ss) > 1 else ""))
    print(f"idle SNAC: channel={idle['channel']} family={idle['service']} subtype=0x{idle['subtype']:04X} "
          f"flags={idle['flags']} bytes={idle['bytes']} {idle['byteOrder']} unit={idle['unit']} active={idle['active']}")
    print("\n".join(rows))


if __name__ == "__main__":
    main(*sys.argv[1:5])
