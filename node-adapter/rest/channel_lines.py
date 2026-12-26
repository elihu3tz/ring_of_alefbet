#!/usr/bin/env python3
"""gate/channel.x as JSON Lines, one row per line, in the row form of clk/clock.luhn.partition.jsonl
(index, line_hex, line_sha256). The text is carried as hex and never run.
usage: channel_lines.py gate/channel.x > x.channel.jsonl"""
import hashlib, json, sys
for i, l in enumerate(open(sys.argv[1], "rb").read().splitlines(keepends=True), 1):
    print(json.dumps({"index": i, "line_hex": l.hex(), "line_sha256": hashlib.sha256(l).hexdigest()}))
