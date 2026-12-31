set -euo pipefail

S="${RUNNER_TEMP:-/tmp}/els"
OUT="$S/out"
PACK_PATH="${YMLC_PACK_PATH:-idles-fuses/ymlc.pack}"
EXPECTED_SHA256="${EXPECTED_YMLC_SHA256:-}"
mkdir -p "$OUT"

HEAD_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo "detached")"
RUN_ID="${GITHUB_RUN_ID:-local}"

# הרצת הבדיקה (שמירת קוד יציאה גם בכישלון)
if python3 -m unittest discover -s tests -p "test_*.py" >"$OUT/check.log" 2>&1; then
  EXIT_CODE=0
else
  EXIT_CODE=$?
fi

# בדיקת SHA256 עבור ymlc.pack
if [[ -f "$PACK_PATH" ]]; then
  ACTUAL_SHA256="$(sha256sum "$PACK_PATH" | awk '{print tolower($1)}')"
else
  ACTUAL_SHA256="MISSING"
fi

EXPECTED_NORM="$(printf '%s' "$EXPECTED_SHA256" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]')"
if [[ -n "$EXPECTED_NORM" && "$ACTUAL_SHA256" == "$EXPECTED_NORM" ]]; then
  MATCH="T"
else
  MATCH="F"
fi

# ייצור רשימת checksums יחסית לתיקיית הפלט
(
  cd "$OUT"
  sha256sum check.log > SHA256SUMS
)

# כתיבת סיכום CHNK יבש
{
  printf 'CHNK|HEAD|%s\n' "$HEAD_SHA"
  printf 'CHNK|GITHUB_RUN|%s\n' "$RUN_ID"
  printf 'CHNK|EXIT|%s\n' "$EXIT_CODE"
  printf 'CHNK|YMLC_PACK|%s|MATCH=%s\n' "$ACTUAL_SHA256" "$MATCH"
  awk '{printf "CHNK|SHA256|%s|%s\n", $2, $1}' "$OUT/SHA256SUMS"
  printf 'CHNK|END\n'
} >"$OUT/summary.chnk"

cat "$OUT/summary.chnk"

exit "$EXIT_CODE"
