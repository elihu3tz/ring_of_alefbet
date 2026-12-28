SP=/tmp./mnt/$elihu3tz.ymlc; D=$(mktemp -d $SP/stream.XXXX); cd $D
cat > els_send.R <<'E'
# .els side: pack bytes on stdin -> bits -> mA -> mV on stdout (int16, little endian), reverse stream.
ohm <- 1000
i <- file("stdin", "rb"); b <- raw(0)
while (length(x <- readBin(i, "raw", 1048576L))) b <- c(b, x)
mA <- as.integer(rawToBits(b))            # bit 0 = 0 mA (ubuntu), bit 1 = 1 mA (els)
mA <- rev(-mA)                            # reverse: last sample first, negative direction
mV <- as.integer(mA * ohm)                # V = I * R
if (Sys.getenv("FAULT") == "polarity") mV <- -mV
if (Sys.getenv("FAULT") == "onebit") { k <- length(mV) %/% 2L; mV[k] <- -1000L - mV[k] }
o <- pipe("cat", "wb"); writeBin(mV, o, size = 2L, endian = "little"); close(o)
cat(sprintf("CHNK|els|bytes=%d|samples=%d|mA0=%d|mA-1=%d|mV=[%d,%d]\n", length(b), length(mA), sum(mA == 0), sum(mA == -1), min(mV), max(mV)), file = stderr())
E
cat > ubuntu_recv.py <<'E'
# ubuntu side: mV on stdin -> mA -> bits, undo the reversal -> pack bytes on stdout.
import array, sys
v = array.array("h"); v.frombytes(sys.stdin.buffer.read())
if sys.byteorder != "little": v.byteswap()
bad = sum(x not in (0, -1000) for x in v)
if bad or len(v) % 8: sys.exit(f"CHNK|ubuntu|illegal_samples={bad}|F")
v.reverse(); bits = [1 if x == -1000 else 0 for x in v]
sys.stdout.buffer.write(bytes(sum(bits[i + k] << k for k in range(8)) for i in range(0, len(bits), 8)))
print(f"CHNK|ubuntu|samples={len(v)}|u8[]={len(v)//8}", file=sys.stderr)
E
H=$(git -C $R rev-parse HEAD); echo "source HEAD=$H shallow=$(git -C $R rev-parse --is-shallow-repository)"
run(){ ( set -o pipefail; n=$1; q=$D/$n.git; git init -q --bare $q; [ -f $R/.git/shallow ] && cp $R/.git/shallow $q/
 git -C $R rev-list --objects HEAD | git -C $R pack-objects -q --stdout | FAULT=$2 Rscript $D/els_send.R \
  | env -i PATH=/usr/bin:/bin python3 -I $D/ubuntu_recv.py | git -C $q index-pack --stdin; rc=$?
 echo "CHNK|stream|$n|pipe_exit=$rc"
 if [ $rc = 0 ]; then git -C $q update-ref refs/heads/reverse $H && git -C $q fsck --full --strict 2>&1 | head -3
  a=$(git -C $R rev-list --objects HEAD | cut -c1-40 | sort | sha256sum); b=$(git -C $q rev-list --objects reverse | cut -c1-40 | sort | sha256sum)
  [ "$a" = "$b" ] && s=T || s=F; echo "CHNK|stream|$n|objects=$(git -C $q rev-list --objects reverse | wc -l)|same_as_source=$s"
  cmp <(git -C $R cat-file blob HEAD:gate/channel.x) <(git -C $q cat-file blob reverse:gate/channel.x) && echo "CHNK|stream|$n|gate/channel.x|identical|T"; fi ) > $1.log 2>&1; }
time { run reverse "" & run polarity polarity & run onebit onebit & wait; }
for n in reverse polarity onebit; do echo "## $n"; cat $n.log; done; git -C $R status --short; echo $PWD
