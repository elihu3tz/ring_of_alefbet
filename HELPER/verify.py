#!/usr/bin/env python3
"""Verify only the recorded K3 states; never contact a plugin."""
import json
import subprocess
import sys

target = sys.argv[1] if len(sys.argv) > 1 else "refs/k3/helper"

def read(path):
    return json.loads(subprocess.check_output(
        ["git", "show", target + ":" + path], text=True))

def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)

k3 = {"U":"00","F":"01","T":"10"}
b = read("BEFORE/plugin.ctx")
a = read("AFTER/plugin.ctx")
d = read("DELTA/xor.reg")
s = read("IDLE/state.json")
names = list(b["registers"])
require(names == list(a["registers"]), "register order")
for doc in (b, a):
    require(doc["encoded"] == [k3[v] for v in doc["registers"].values()],
            "K3 encoding")
xor = [format(int(x,2) ^ int(y,2), "02b")
       for x,y in zip(b["encoded"],a["encoded"])]
require(xor == d["xor"], "bitwise delta")
require(d["changed"] == [n for n,x in zip(names,xor) if x != "00"],
        "changed register list")
inputs = s["inputs"]
require(inputs["PLUGIN"] == a["registers"]["R0:plugin_enabled"], "plugin input")
require(inputs["MCP"] == a["registers"]["R3:mcp_operational"], "MCP input")
require(inputs["AUTH"] == a["registers"]["R5:authorization_granted"], "AUTH input")
require(all(x in k3 for x in inputs.values()), "K3 input domain")
activation = "F" if "F" in inputs.values() else ("U" if "U" in inputs.values() else "T")
idle = {"F":"T","U":"U","T":"F"}[activation]
require(s["activation"] == activation and s["idle"] == idle, "K3 AND / NOT")
require(s["exit_u8"] == {"hex":"00","binary":"00000000"} if activation == "T"
        else s["exit_u8"] == {"hex":"01","binary":"00000001"} if activation == "F"
        else s["exit_u8"] is None, "EXIT mapping")
print(json.dumps({"status":"OK","xor":xor,"activation":activation,
                  "idle":idle,"source":"recorded_model_not_live"}, indent=2))
