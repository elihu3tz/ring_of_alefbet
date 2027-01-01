"""log2console.py <run_id> <logs_dir> <out_dir>: a GitHub Actions run log (its CHNK lines, with their runner time)
as console.log, in the form of @elihu3tz:console.log ("== <name> · <UTC> · <job> ==" then one row per line),
and as OTLP logs + traces in the shape of telemetry/run_spice_otlp.py (the els-telemetry monitor).
trace/span ids are sha256 of run id and job, so the same log gives the same files (isolated == namespace)."""
import sys, os, json, re, hashlib, datetime
run_id, logs_dir, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
TS = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\.(\d+)Z (.*)$")
def nano(ts, frac): return str(int(datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).timestamp()) * 10**9 + int((frac + "000000000")[:9]))
def attr(k, v):
    if isinstance(v, int): return {"key": k, "value": {"intValue": str(v)}}
    return {"key": k, "value": {"stringValue": str(v)}}
def sev(line):
    m = re.search(r"exit=(\d+)", line)
    return "INFO" if (m is None or m.group(1) == "0") else "WARN"
console, spans, records = [], [], []
resource = {"attributes": [attr("service.name", "sch-k3.els.console"), attr("github.repository", "elihu3tz/ring_of_alefbet"), attr("github.run_id", run_id)]}
scope = {"name": "sch-k3.log2console", "version": "1"}
for job in sorted(f[:-len(".chnk.log")] for f in os.listdir(logs_dir) if f.endswith(".chnk.log")):
    rows = [TS.match(l.rstrip("\n")) for l in open(os.path.join(logs_dir, job + ".chnk.log"), encoding="utf-8")]
    rows = [m for m in rows if m]
    tid = hashlib.sha256(("%s|%s" % (run_id, job)).encode()).hexdigest()[:32]; sid = tid[:16]
    console.append("== els · %sZ · %s ==" % (rows[0].group(1), job))
    for m in rows:
        console.append("%s  %sZ   %s" % (job, m.group(1), m.group(3)))
        records.append({"timeUnixNano": nano(m.group(1), m.group(2)), "severityText": sev(m.group(3)),
                        "body": {"stringValue": m.group(3)}, "traceId": tid, "spanId": sid})
    last = [m.group(3) for m in rows if re.search(r"\|exit=\d+$", m.group(3))][-1:]
    code = 1 if last and last[0].endswith("exit=0") else 2
    spans.append({"traceId": tid, "spanId": sid, "name": "els.job." + job, "kind": 1,
                  "startTimeUnixNano": nano(rows[0].group(1), rows[0].group(2)), "endTimeUnixNano": nano(rows[-1].group(1), rows[-1].group(2)),
                  "status": {"code": code}, "attributes": [attr("chnk.lines", len(rows)), attr("chnk.last", last[0] if last else "U")]})
    console.append("")
logs = {"resourceLogs": [{"resource": resource, "scopeLogs": [{"scope": scope, "logRecords": records}]}]}
traces = {"resourceSpans": [{"resource": resource, "scopeSpans": [{"scope": scope, "spans": spans}]}]}
open(os.path.join(out, "console.log"), "w", encoding="utf-8").write("\n".join(console))
for n, o in (("otlp-logs.json", logs), ("otlp-traces.json", traces)):
    json.dump(o, open(os.path.join(out, n), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("CHNK|console|run=%s|jobs=%d|lines=%d|records=%d" % (run_id, len(spans), len(records), len(records)))
