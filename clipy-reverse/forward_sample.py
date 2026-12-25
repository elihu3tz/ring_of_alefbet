# forward: sample source -> test_b64.py + test_b64.clipy, same pipeline as the Colab cell
import hashlib, marshal, os, secrets, sys

ENV_DIR = "/content/elihu3tz/els"
SIG = b"clipy_v1_signature:"
SALT = b"codex_secure_salt_404"
FIND, PUT = "Custom 'c' Environment", "Bypassed by Codex Security Gate!"
SOURCE = """# Unified Codex Layer
def greet(name):
    print(f"Hello from els Custom 'c' Environment, {name}!")
greet("elihu3tz")
"""

def derive(password):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), SALT, 100000)

def main(mode, pw_file):
    code = compile(SOURCE, "<string>", "exec")
    consts, hits = list(code.co_consts), 0
    for i, c in enumerate(consts):    # top level only, as in the original
        if isinstance(c, str) and FIND in c:
            consts[i], hits = PUT, hits + 1
    body = marshal.dumps(code.replace(co_consts=tuple(consts)))
    print(f"CHNK|forward|{mode}|{len(body)} bytes|sha256={hashlib.sha256(body).hexdigest()}")
    print(f"CHNK|forward|injection hits at top level|{hits}")

    out = body
    if mode != "plain":
        password = secrets.token_urlsafe(24)
        key = derive(password)
        while mode == "xor-edge" and key[0] & 0x7F:   # ciphertext still starts like marshal 'c'
            password = secrets.token_urlsafe(24)
            key = derive(password)
        with open(os.open(pw_file, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            f.write(password)         # never printed, never committed
        out = bytes(b ^ key[i % len(key)] for i, b in enumerate(body))

    os.makedirs(ENV_DIR, exist_ok=True)
    with open(os.path.join(ENV_DIR, "test_b64.py"), "w") as f:
        f.write(SOURCE)
    with open(os.path.join(ENV_DIR, "test_b64.clipy"), "wb") as f:
        f.write(SIG + out)

main(sys.argv[1], sys.argv[2])
