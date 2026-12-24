# Schema fuse: T = body matches its $schema, F = it does not, U = the schema could not be read or used.
import hashlib, json, sys, urllib.request
from jsonschema import exceptions, validators

def fuse(body, load):
    try:
        raw = load(body["$schema"])
        schema = json.loads(raw)
        cls = validators.validator_for(schema)
        cls.check_schema(schema)
        errors = sorted(cls(schema).iter_errors(body), key=lambda e: list(map(str, e.path)))
    except Exception as e:
        return "U", None, [f"{type(e).__name__}: {e}"]
    return ("F" if errors else "T"), hashlib.sha256(raw).hexdigest(), [
        "/".join(map(str, e.path)) + ": " + e.message for e in errors]

def http(url):
    if not url.startswith("https://api.coinversa.ai/schemas/"):
        raise ValueError("unexpected schema address")
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()

if __name__ == "__main__":
    body = json.load(open(sys.argv[1], encoding="utf-8"))
    value, sha, notes = fuse(body, http)
    print(f"CHNK|fuse|schema|sha256={sha}")
    for n in notes:
        print("CHNK|fuse|schema|note|" + n.replace("\n", " ")[:300])
    print(f"CHNK|fuse|schema|markets={len(body['markets'])}|{value}")
    print(f"CHNK|fuse|NOT(schema)|{dict(T='F', F='T', U='U')[value]}")
    sys.exit({"T": 0, "F": 125}.get(value, 2))
