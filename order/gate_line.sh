#!/usr/bin/env bash
# gate_line.sh LINE_FILE -- opens post.gate on the other side's suffix.xof line (CHNK|suffix.xof|shake128|<hex>|from=<name>|sample=...).
# exit 0 open, 125 closed, 2 no hex in the line. root=$elihu3tz env=$els
h=$(cd "$(dirname "$0")" && pwd); l=$(cat "$1") || exit 2
x=$(grep -oE 'shake128\|[0-9a-f]{64}(\||$)' <<<"$l" | cut -d'|' -f2)
[ -n "$x" ] || { echo "CHNK|post.gate|exit=2|no suffix in the line"; exit 2; }
echo "CHNK|suffix.side|$(grep -oE 'from=[^|]*' <<<"$l")|$(grep -oE 'sample=[^|]*' <<<"$l")"
exec python3 -I "$h/two_sides.py" "$h/suffix.blob" CHNK nespace:format/suffix.xof "$x"
