# read.sh OUT_DIR: hf-cli from inside a .clipy (clipy-hf/hf_clipy.py) reads talk/dot.cells of the public model repo, without a token.
# A file that is not there is a quiet end, exit 0: --include matches nothing and hf-cli exits 0. Any other exit of hf-cli goes out as it is.
set -u; H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); O=$1; PY=${PY:-python3}; mkdir -p "$O/dl"
export HF_HUB_DISABLE_IMPLICIT_TOKEN=1 HF_HUB_DISABLE_TELEMETRY=1 NO_COLOR=1 HF_HOME="$O/home"
"$PY" "$H/hf_clipy.py" pack "$O/hf.clipy" || exit $?
"$PY" "$H/hf_clipy.py" run "$O/hf.clipy" download Elihu3tz/ring-of-alefbet --include talk/dot.cells --local-dir "$O/dl" > "$O/hf.out" 2>&1; rc=$?
echo "CHNK|exit|hf.clipy download|$rc"; [ $rc -eq 0 ] || { tail -n 3 "$O/hf.out" | cut -c1-300; exit $rc; }
f="$O/dl/talk/dot.cells"; found=0
if [ -f "$f" ]; then
  found=1; mkdir -p "$O/out"; cp "$f" "$O/out/dot.cells"; head -n 1 "$O/dl/.cache/huggingface/download/talk/dot.cells.metadata" > "$O/out/revision"
  echo "CHNK|dot-hf|read|bytes=$(wc -c < "$f")|md5=$(md5sum < "$f" | cut -c1-32)|sha2=$(sha256sum < "$f" | cut -c1-64)|revision=$(cut -c1-12 "$O/out/revision")"
else echo "CHNK|dot-hf|read|talk/dot.cells|there=0|waiting for the first line of DOT"; fi
[ -z "${GITHUB_OUTPUT:-}" ] || echo "found=$found" >> "$GITHUB_OUTPUT"
