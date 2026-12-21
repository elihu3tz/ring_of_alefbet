"""ICQ/AIM OSCAR codec: FLAP, SNAC, TLV (big-endian).
Sources: ox.github.io/iserverd-oscar-mirror/basic.html ; dpkt aim.py (chromium mirror).
Declarative codec only: no network I/O, no login."""
import struct

FLAP_ID = 0x2A
CHANNELS = {1: "NEW_CONN", 2: "SNAC", 3: "ERROR", 4: "CLOSE", 5: "KEEPALIVE"}

def flap(channel, seq, data=b""):
    return struct.pack(">BBHH", FLAP_ID, channel, seq & 0xFFFF, len(data)) + data

def unflap(buf):
    aid, ch, seq, ln = struct.unpack(">BBHH", buf[:6])
    if aid != FLAP_ID: raise ValueError("not a FLAP frame")
    return {"channel": ch, "channel_name": CHANNELS.get(ch), "seq": seq, "data": buf[6:6 + ln]}, buf[6 + ln:]

def snac(family, subtype, flags=0, reqid=0, data=b""):
    return struct.pack(">HHHI", family, subtype, flags, reqid) + data

def unsnac(buf):
    fam, sub, fl, rid = struct.unpack(">HHHI", buf[:10])
    return {"family": fam, "subtype": sub, "flags": fl, "reqid": rid, "data": buf[10:]}

def tlv(t, v):
    return struct.pack(">HH", t, len(v)) + v

def untlvs(buf):
    out = []
    while len(buf) >= 4:
        t, l = struct.unpack(">HH", buf[:4]); out.append((t, buf[4:4 + l])); buf = buf[4 + l:]
    return out

if __name__ == "__main__":
    import json
    # example: SNAC(0x0004,0x0006) on channel 2, TLV 0x0002 carrying a text body
    body = tlv(0x0002, "tel:///א".encode("utf-8"))
    frame = flap(2, 1, snac(0x0004, 0x0006, 0, 1, body))
    f, rest = unflap(frame); s = unsnac(f["data"]); t = untlvs(s["data"])
    print(json.dumps({"frame_hex": frame.hex(), "flap": {k: v for k, v in f.items() if k != "data"},
        "snac": {k: v for k, v in s.items() if k != "data"},
        "tlvs": [(hex(a), b.decode()) for a, b in t], "roundtrip": frame == flap(2,1,snac(0x0004,0x0006,0,1,body)) and rest == b""}, ensure_ascii=False))
