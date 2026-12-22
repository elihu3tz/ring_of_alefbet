#!/usr/bin/env python3
"""user-handshake filter: the owner's Hebrew -> chunkic lines, before sending to all letters.
Usage: python3 -I chnk_filter.py [TASK] < text      (TASK default EVAL)
Out:  one CHNK|owner|all|say line with the words verbatim (| escaped as ¦) + their int8 (ISO-8859-8) hex,
      plus one CHNK|owner|<letter>|grade line for each grade written as  <letter>=<n>  or  <letter>: <n>.
The filter adds nothing of its own: no reading, no translation."""
import re, sys
LET = "אבגדהוזחטיךכלםמןנסעףפץצקרשת"
task = (sys.argv[1] if len(sys.argv) > 1 else "EVAL").upper()
text = sys.stdin.read().strip()
flat = " ".join(text.split()).replace("|", "¦")
try:
    i8 = flat.encode("iso-8859-8").hex()
except UnicodeEncodeError:
    i8 = "U"
print(f"CHNK|owner|all|say|{task}|T|he={flat}|int8={i8}|src=owner")
for m in re.finditer(rf"(?<![{LET}\w])([{LET}])\s*[=:]\s*(\d+(?:\.\d+)?)", text):
    print(f"CHNK|owner|{m.group(1)}|grade|{task}|T|score={m.group(2)}|src=owner")
