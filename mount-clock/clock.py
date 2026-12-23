# clock.py — owner 19:04: "חבר את שעון הutc בu8[int8] ועטוף במעטפת .mos ואת כל הdeck.gl חבר אליו ב.clipy"
# UTC clock: the ring clock's format (ring-clock.yml: date -u +%Y-%m-%dT%H:%M:%SZ), read on the runner.
# u8[]: its bytes; int8: the same bytes as signed values. .mos: MOS1 (mos.py). .clipy: ring-of-ma/clipy/1.
# Usage: clock.py <out dir> <utc> <deck.gl list file: repo|ref|path|blob per line>
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mos
out, utc, decks = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
u8 = utc.encode("ascii"); i8 = [b - 256 if b > 127 else b for b in u8]
open(os.path.join(out, "clock.u8"), "wb").write(u8)
open(os.path.join(out, "clock.int8"), "w", encoding="utf-8", newline="\n").write("int8=" + ",".join(map(str, i8)) + "\n")
mp = os.path.join(out, "utc-clock.mos")
mos.pack(mp, [os.path.join(out, "clock.u8"), os.path.join(out, "clock.int8")])
mb = open(mp, "rb").read(); msha = hashlib.sha256(mb).hexdigest()
blob = hashlib.sha1(b"blob %d\0" % len(u8) + u8).hexdigest()
print("CHNK|owner|all|clock|utc=%s|u8_bytes=%d|u8_hex=%s|blob=%s" % (utc, len(u8), u8.hex(), blob))
print("CHNK|owner|all|clock|int8=%s" % ",".join(map(str, i8)))
print("CHNK|owner|all|clock|utc-clock.mos|bytes=%d|sha256=%s" % (len(mb), msha))
chnk = ["CHNK|clock|utc|%s|u8[%d]|blob=%s" % (utc, len(u8), blob), "CHNK|clock|mos|utc-clock.mos|sha256=%s" % msha]
for line in open(decks, encoding="utf-8"):
    line = line.strip()
    if not line: continue
    repo, ref, path, b = line.split("|")
    chnk.append("CHNK|deck.gl|%s@%s:%s|blob=%s|link=utc-clock.mos|T" % (repo, ref, path, b))
clipy = {"schema": "ring-of-ma/clipy/1", "version": "0.1.0", "source": "user-handshake", "target": ["@elihu3tz"],
         "state": "PROPOSED", "root": "@elihu3tz", "environment": ".els",
         "view": {"format": "clipy JSON UTF-8", "observer": "user-handshake", "fields": ["chnk", "clock", "deck.gl"]},
         "clock": {"utc": utc, "u8": u8.hex(), "int8": i8, "mos": "utc-clock.mos", "mos_sha256": msha},
         "deck.gl": [dict(zip(("repo", "ref", "path", "blob"), l.strip().split("|"))) for l in open(decks, encoding="utf-8") if l.strip()],
         "chnk": chnk, "actual_access_changes": False}
cp = os.path.join(out, "deck.gl.clipy")
open(cp, "w", encoding="utf-8", newline="\n").write(json.dumps(clipy, ensure_ascii=False, indent=2) + "\n")
for c in chnk[2:]: print("CHNK|owner|all|" + c[5:])
print("CHNK|owner|all|clock|deck.gl.clipy|sha256=%s" % hashlib.sha256(open(cp, "rb").read()).hexdigest())
