#!/bin/bash
# run-all.sh: every SCH-K3 run, one line "<run> <T|F|U>" each, into $OUT (default sch-k3/out/k3.txt).
# Each line states an expected outcome; a run that cannot start is U. The verdict is FRAME.jl's (core.jl).
# Interpreters default to docker images on GitHub; set PY312 / PY313 / PYPY / ELIXIR to local commands to run elsewhere.
set -u
export LC_ALL=C.UTF-8
W=$(cd -- "$(dirname -- "$0")/.." && pwd); cd "$W"
I=sch-k3/in; O=sch-k3/out; mkdir -p "$O"; OUT=${OUT:-$O/k3.txt}; : > "$OUT"
D="docker run --rm -i -v $W:/w -w /w"
PY312=${PY312:-"$D python:3.12-slim python"}; PY313=${PY313:-"$D python:3.13-slim python"}
PYPY=${PYPY:-"$D pypy:3.10-slim pypy3"}; ELIXIR=${ELIXIR:-"$D elixir:1.14-slim elixir"}
k3() { printf '%s %s\n' "$1" "$2" | tee -a "$OUT"; }
ok() { "$@" >/dev/null 2>&1 && echo T || echo F; }
has() { case $1 in docker*) command -v docker >/dev/null;; *) command -v ${1%% *} >/dev/null;; esac; }
probe() { has "$2" && k3 "$1" "$3" || k3 "$1" U; }

# 1. the qasm: base64 back to the archive, sha256 as its SCH-META says
Q=$I/SCH-K3-MOS-FET.qasm; A=$O/SCH-K3-MOS-FET.pyz.pyq
grep '^// SCH-B64 ' "$Q" | cut -c12- | tr -d '\n' | base64 -d > "$A"
want=$(grep -o '"sha256":"[0-9a-f]*"' "$Q" | head -1 | cut -d'"' -f4)
[ "$(sha256sum < "$A" | cut -c1-64)" = "$want" ] && k3 qasm.decode.sha256 T || k3 qasm.decode.sha256 F

# 2. both archives on CPython 3.12, 3.13 and PyPy: exit 0 and integrity T
for a in "$A" "$I/SCH-K3.pyz.pyq"; do
        n=$(basename "$a" .pyz.pyq)
        for p in PY312 PY313 PYPY; do
                cmd=${!p}; out=$($cmd -I "$a" 2>&1); e=$?
                if ! has "$cmd"; then k3 "$n.$p" U
                elif [ $e = 0 ] && [[ $out == *'"integrity": "T"'* ]]; then k3 "$n.$p" T; else k3 "$n.$p" F; fi
        done
done

# 3. sch_k3.py on all three; its pyc on 3.12, and refused (bad magic) on 3.13
for p in PY312 PY313 PYPY; do cmd=${!p}; has "$cmd" || { k3 "sch_k3.py.$p" U; continue; }
        [[ $($cmd -I $I/sch_k3.py 2>&1) == *'"format": "CNBF/1"'* ]] && k3 "sch_k3.py.$p" T || k3 "sch_k3.py.$p" F; done
[[ $($PY312 -I $I/sch_k3.cpython-312.pyc 2>&1) == *'"format": "CNBF/1"'* ]] && k3 pyc.PY312 T || k3 pyc.PY312 F
[[ $($PY313 -I $I/sch_k3.cpython-312.pyc 2>&1) == *'Bad magic number'* ]] && k3 pyc.PY313.refused T || k3 pyc.PY313.refused F

# 4. the cache chain, read as data on 3.12: the cache holds _2; does it hold the pyc of sch_k3.py?
chain=$($PY312 -I -c '
import runpy, hashlib, _imp
I = "sch-k3/in/"
g = runpy.run_path(I + "sch_k3_cache.cpython-312.pyc"); b = g["CACHE_BYTES"]; m = g["CACHE_META"]
src = open(I + "sch_k3.py", "rb").read()
key = int.from_bytes(b"\xcb\r\r\n", "little")
print("T" if hashlib.sha256(b).hexdigest() == m["sha256"] else "F")
print("T" if b == open(I + "sch_k3.cpython-312_2.pyc", "rb").read() else "F")
print("T" if m["source_hash"] == _imp.source_hash(key, src).hex() else "F")' 2>&1)
set -- $chain
k3 cache.sha256 "${1:-U}"; k3 cache.holds_2 "${2:-U}"; k3 cache.matches.sch_k3.py "${3:-U}"

# 5. the handshake checkers on the owner's weights (536 B): ACK ... T T T
H=handshake/langs; S=handshake/src
[ -d $S ] || { mkdir -p $S; t=$(mktemp -d); sh handshake/unpack.sh handshake/chnk-handshake.xmlc "$t" >/dev/null && cp "$t"/* $S/; }
w=$(/bin/bash $S/chnk-handshake send $S/weights_accum.chnk; echo x); w=${w%x}
want="ACK chnk/1 536 11 0 T T F T T"   # RESULT SPECTRAL NAND NAND(NAND) NAND(XOR)
[ "$(printf %s "$w" | /bin/bash $S/chnk-handshake check)" = "$want" ] && k3 handshake.bash T || k3 handshake.bash F
[[ $(printf %s "$w" | bash $H/check-reg.sh) == "REG chnk/1 HEAD=T LINES=T SPECTRAL=T BYTES=U LAW=U" ]] && k3 handshake.reglang T || k3 handshake.reglang F
gcc -O2 -o $O/bf $H/bf.c 2>/dev/null && { [ "$(printf %s "$w" | tail -n +2 | $O/bf $H/spectral.bf)" = T ] && k3 handshake.brainfuck T || k3 handshake.brainfuck F; } || k3 handshake.brainfuck U
if ZIG=${ZIG:-$(command -v zig)}; [ -n "$ZIG" ]; then
        $ZIG build-exe $H/check.zig -O ReleaseSmall -femit-bin=$O/check-zig >/dev/null 2>&1 &&
        { [ "$(printf %s "$w" | (cd $S && CHNK_LAW=./chnk_accum.sh "$W/$O/check-zig"))" = "$want" ] && k3 handshake.zig T || k3 handshake.zig F; } || k3 handshake.zig F
else k3 handshake.zig U; fi
if has "$ELIXIR"; then
        [ "$(printf %s "$w" | $ELIXIR -e 'File.cd!("handshake/src"); Code.eval_file("../langs/check.exs")' 2>/dev/null)" = "$want" ] && k3 handshake.elixir T || k3 handshake.elixir F
else k3 handshake.elixir U; fi
echo "runs: $(wc -l < "$OUT")"
