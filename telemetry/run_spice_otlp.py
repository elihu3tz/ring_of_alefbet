#!/usr/bin/env python3
"""Run ngspice -b on a SCH-K3 .cir file and write OTLP JSON + YAML telemetry.

Stdlib only. The .cir file is read, never modified.

Each value gets a status:
  T = printed by ngspice and equal to the value in the file's EXPECTED comment
  F = printed by ngspice and different from EXPECTED
  U = not printed, or its `let` line failed in ngspice (no guessing)

Trace and span ids are generated here for the OTLP shape; they do not come
from any external telemetry system. No data is sent anywhere: output is files.

Usage: run_spice_otlp.py <file.cir> <out_dir>
"""
import datetime
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import time

THRESHOLD = 0.9

# EXPECTED comment row name -> ngspice vector name
CODE_VARS = {
    "STATUS": "status_code",
    "BIT15": "bit15_code",
    "U8": "u8_code",
    "NOT": "not_code",
    "INV": "inv_code",
    "XOR": "xor_code",
    "AND": "and_code",
    "NAND": "nand_code",
    "ACTIVATION": "activation_code",
    "IDLE": "idle_code",
}


def nospace(s):
    return re.sub(r"\s+", "", s)


def parse_expected(cir_text):
    """Read the `* EXPECTED` comment block: NAME HEX DECIMAL ..."""
    expected = {}
    in_block = False
    for line in cir_text.splitlines():
        if line.startswith("* EXPECTED"):
            in_block = True
            continue
        if not in_block or not line.startswith("*"):
            continue
        m = re.match(r"^\*\s+([A-Z0-9]+)\s+(\S+)\s+(\d+)", line)
        if m and m.group(1) in CODE_VARS:
            expected[CODE_VARS[m.group(1)]] = {"hex": m.group(2), "value": int(m.group(3))}
        m = re.search(r"EXPECTED=(\d+)/(\d+)", line)
        if m:
            expected["checks"] = {"hex": None, "value": int(m.group(1))}
    m = re.search(r"EXPECTED_CHECKS=(\d+)", cir_text)
    if m and "checks" not in expected:
        expected["checks"] = {"hex": None, "value": int(m.group(1))}
    return expected


def parse_lets(cir_text):
    """All `let NAME = RHS` lines in order."""
    lets = []
    for line in cir_text.splitlines():
        m = re.match(r"^\s*let\s+([A-Za-z0-9_]+)\s*=\s*(.+?)\s*$", line)
        if m:
            lets.append((m.group(1), m.group(2)))
    return lets


def parse_output(out):
    printed = {}
    for line in out.splitlines():
        m = re.match(r"^\s*([A-Za-z0-9_()]+)\s*=\s*([-+0-9.eE]+)\s*$", line)
        if m:
            try:
                printed[m.group(1)] = float(m.group(2))
            except ValueError:
                pass
    rhs_errors = re.findall(r'Error: RHS "([^"]*)" invalid', out)
    unavailable = re.findall(r"vector (\S+) is not available", out)
    return printed, rhs_errors, unavailable


def failed_lets(lets, rhs_errors):
    errs = [nospace(e) for e in rhs_errors]
    failed = {}
    for name, rhs in lets:
        r = nospace(rhs)
        for e in errs:
            if e and r.startswith(e):
                failed.setdefault(name, []).append(rhs)
                break
    return failed


def status_of(observed, expected):
    if observed is None or expected is None:
        return "U"
    return "T" if observed == expected else "F"


def derived_from_voltages(printed):
    """Recompute words from printed node voltages (threshold 0.9 V).
    Only uses voltages that ngspice actually printed."""
    def bit(node):
        v = printed.get("v(%s)" % node)
        return None if v is None else int(v > THRESHOLD)

    out = {}
    bits = [bit("s%d" % i) for i in range(8)]
    if None not in bits:
        out["u8_code"] = sum(b << i for i, b in enumerate(bits))
    b15 = bit("s15")
    if b15 is not None:
        out["bit15_code"] = b15
    reserved = [bit("s%d" % i) for i in range(8, 15)]
    if "u8_code" in out and b15 is not None and None not in reserved:
        out["status_code"] = out["u8_code"] + (b15 << 15) + sum(b << (8 + i) for i, b in enumerate(reserved))
    for name, node in (("activation_code", "activation"), ("idle_code", "idle")):
        b = bit(node)
        if b is not None:
            out[name] = b
    return out


def nano(t):
    return str(int(t * 1e9))


def attr(key, value):
    if isinstance(value, bool):
        return {"key": key, "value": {"boolValue": value}}
    if isinstance(value, int):
        return {"key": key, "value": {"intValue": str(value)}}
    if isinstance(value, float):
        return {"key": key, "value": {"doubleValue": value}}
    return {"key": key, "value": {"stringValue": "" if value is None else str(value)}}


def to_yaml(obj, indent=0):
    pad = "  " * indent
    lines = []
    if isinstance(obj, dict):
        if not obj:
            return [pad + "{}"]
        for k, v in obj.items():
            key = json.dumps(str(k), ensure_ascii=False)
            if isinstance(v, (dict, list)) and v:
                lines.append("%s%s:" % (pad, key))
                lines.extend(to_yaml(v, indent + 1))
            else:
                lines.append("%s%s: %s" % (pad, key, scalar(v)))
    elif isinstance(obj, list):
        if not obj:
            return [pad + "[]"]
        for v in obj:
            if isinstance(v, (dict, list)) and v:
                sub = to_yaml(v, indent + 1)
                lines.append("%s- %s" % (pad, sub[0].lstrip()))
                lines.extend(sub[1:])
            else:
                lines.append("%s- %s" % (pad, scalar(v)))
    else:
        lines.append(pad + scalar(obj))
    return lines


def scalar(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, (dict, list)):
        return "{}" if isinstance(v, dict) else "[]"
    return json.dumps(v, ensure_ascii=False)


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    cir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    with open(cir, "rb") as f:
        raw = f.read()
    cir_text = raw.decode("utf-8", errors="replace")
    cir_sha = hashlib.sha256(raw).hexdigest()

    cmd = ["ngspice", "-b", os.path.basename(cir)]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(cir)),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        rc = p.returncode
        out = p.stdout.decode("utf-8", errors="replace")
        run_error = None
    except (OSError, subprocess.TimeoutExpired) as e:
        rc, out, run_error = None, "", "%s: %s" % (type(e).__name__, e)
    t1 = time.time()

    with open(os.path.join(out_dir, "ngspice.out.txt"), "w", encoding="utf-8") as f:
        f.write(out)

    expected = parse_expected(cir_text)
    lets = parse_lets(cir_text)
    printed, rhs_errors, unavailable = parse_output(out)
    failed = failed_lets(lets, rhs_errors)
    derived = derived_from_voltages(printed)

    values = {}
    for name in list(CODE_VARS.values()) + ["checks"]:
        exp = expected.get(name, {}).get("value")
        obs = printed.get(name)
        let_failed = name in failed
        obs_int = None
        if obs is not None and not let_failed and float(obs).is_integer():
            obs_int = int(obs)
        st = "U" if let_failed else status_of(obs_int, exp)
        entry = {
            "expected": exp,
            "observed_printed": obs,
            "let_failed": let_failed,
            "status": st,
        }
        if name in derived:
            entry["derived_from_printed_voltages"] = derived[name]
            entry["derived_status"] = status_of(derived[name], exp)
        values[name] = entry

    n_t = sum(1 for v in values.values() if v["status"] == "T")
    n_f = sum(1 for v in values.values() if v["status"] == "F")
    n_u = sum(1 for v in values.values() if v["status"] == "U")
    run_status = "U" if rc is None else ("T" if rc == 0 else "F")

    trace_id = secrets.token_hex(16)
    span_id = secrets.token_hex(8)
    gh = {k: os.environ.get(k) for k in ("GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_SHA",
                                          "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_WORKFLOW")}
    resource = {"attributes": [attr("service.name", "sch-k3.els.spice")]
                + [attr("github." + k.lower().replace("github_", ""), v) for k, v in gh.items() if v]}
    scope = {"name": "sch-k3.run_spice_otlp", "version": "1"}

    span_attrs = [
        attr("process.command", " ".join(cmd)),
        attr("process.exit_code", rc if rc is not None else "U"),
        attr("cir.path", cir),
        attr("cir.sha256", cir_sha),
        attr("ngspice.rhs_errors", len(rhs_errors)),
        attr("chnk.values.T", n_t),
        attr("chnk.values.F", n_f),
        attr("chnk.values.U", n_u),
    ]
    for name, v in values.items():
        span_attrs.append(attr("chnk.%s.status" % name, v["status"]))
    traces = {"resourceSpans": [{"resource": resource, "scopeSpans": [{"scope": scope, "spans": [{
        "traceId": trace_id, "spanId": span_id, "name": "ngspice.batch",
        "startTimeUnixNano": nano(t0), "endTimeUnixNano": nano(t1), "kind": 1,
        "status": {"code": 1 if rc == 0 else 2, "message": run_error or ""},
        "attributes": span_attrs}]}]}]}

    points = []
    for name, v in values.items():
        if v["observed_printed"] is not None and not v["let_failed"]:
            points.append({"timeUnixNano": nano(t1), "asDouble": v["observed_printed"],
                           "attributes": [attr("chnk.name", name), attr("chnk.status", v["status"])]})
    metrics = {"resourceMetrics": [{"resource": resource, "scopeMetrics": [{"scope": scope, "metrics": [
        {"name": "sch_k3.code", "unit": "1", "gauge": {"dataPoints": points}},
        {"name": "sch_k3.run.duration", "unit": "s",
         "gauge": {"dataPoints": [{"timeUnixNano": nano(t1), "asDouble": round(t1 - t0, 6)}]}},
    ]}]}]}

    log_records = [{"timeUnixNano": nano(t1), "severityText": "INFO" if rc == 0 else "ERROR",
                    "body": {"stringValue": "ngspice exit=%s T=%d F=%d U=%d" % (rc, n_t, n_f, n_u)},
                    "traceId": trace_id, "spanId": span_id}]
    for e in rhs_errors:
        log_records.append({"timeUnixNano": nano(t1), "severityText": "WARN",
                            "body": {"stringValue": 'ngspice Error: RHS "%s" invalid' % e},
                            "traceId": trace_id, "spanId": span_id})
    logs = {"resourceLogs": [{"resource": resource, "scopeLogs": [{"scope": scope, "logRecords": log_records}]}]}

    utc = datetime.datetime.fromtimestamp(t1, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    summary = {
        "chnk": "CHNK|TELEMETRY|ELS|SPICE|sch-k3-http404-bit15",
        "note": "trace/span ids generated by this script; no external telemetry endpoint",
        "utc": utc,
        "cir": {"path": cir, "sha256": cir_sha},
        "run": {"command": " ".join(cmd), "exit_code": rc, "status": run_status,
                "error": run_error, "start": nano(t0), "end": nano(t1)},
        "ngspice": {"rhs_errors": len(rhs_errors), "failed_lets": sorted(failed),
                    "unavailable_vectors": sorted(set(unavailable))},
        "values": values,
        "counts": {"T": n_t, "F": n_f, "U": n_u},
        "otlp": {"traces": traces, "metrics": metrics, "logs": logs},
    }

    for fname, obj in (("otlp-traces.json", traces), ("otlp-metrics.json", metrics),
                       ("otlp-logs.json", logs), ("summary.json", summary)):
        with open(os.path.join(out_dir, fname), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    with open(os.path.join(out_dir, "telemetry.yaml"), "w", encoding="utf-8") as f:
        f.write("\n".join(to_yaml(summary)) + "\n")

    lines = ["CHNK|ELS|SPICE|FILE|%s|sha256=%s" % (os.path.basename(cir), cir_sha),
             "CHNK|ELS|SPICE|RUN|exit=%s|%s" % (rc, run_status)]
    for name, v in values.items():
        extra = ""
        if "derived_from_printed_voltages" in v:
            extra = "|derived=%s|%s" % (v["derived_from_printed_voltages"], v["derived_status"])
        lines.append("CHNK|%s|expected=%s|printed=%s|%s%s" % (
            name, v["expected"], v["observed_printed"], v["status"], extra))
    lines.append("CHNK|COUNTS|T=%d|F=%d|U=%d" % (n_t, n_f, n_u))
    lines.append("CHNK|SIG|smol|UTC=%s" % utc)
    text = "\n".join(lines) + "\n"
    with open(os.path.join(out_dir, "result.chnk"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text, end="")
    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as f:
            f.write("```\n" + text + "```\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
