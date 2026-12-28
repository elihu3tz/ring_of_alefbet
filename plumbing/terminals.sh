#!/bin/bash
# terminals.sh <console dir> <out dir>: the ESP terminals of gate/frame.asm, once per scheduled hour, as console.log + OTLP (els/console-log).
# GET only, by POLICY READ_ONLY / WAKE F / PUSH F of frame.asm. The exit is communicated; it does not judge the hour.
set -uo pipefail
con=$1; out=$2; w=$(mktemp -d); mkdir -p "$w/logs" "$out"
{
  python3 -I gate/frame_handler.py gate/frame.asm > "$w/frames.txt"; h=$?
  grep '^CHNK|' "$w/frames.txt"; echo "CHNK|terminals|handler|exit=$h"
  python3 -I gate/esp_terminal.py gate/frame.asm "$w/frames.txt"; e=$?
  echo "CHNK|terminals|esp|exit=$((h | e))"
  python3 -I gate/hf_terminal.py gate/frame.asm ${HF_OUT:+"$HF_OUT"}; f=$?
  echo "CHNK|terminals|esp+hf|exit=$((h | e | f))"
} 2>&1 | while IFS= read -r l; do printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%S.%NZ)" "$l"; done > "$w/logs/terminals.chnk.log"
cut -d' ' -f2- "$w/logs/terminals.chnk.log"
rc=$(tail -n1 "$w/logs/terminals.chnk.log" | sed -n 's/.*|exit=\([0-9]*\)$/\1/p')
python3 -I "$con/telemetry/log2console.py" "$GITHUB_RUN_ID" "$w/logs" "$out"; c=$?; echo "CHNK|terminals|console.log|exit=$c"
rm -rf "$w"; exit $(( ${rc:-1} | c ))
