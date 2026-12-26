# reverse: test_b64.clipy -> code object -> test_b64.reverse.pyc
import dis, getpass, hashlib, importlib.util, marshal, os, struct, types

ENV_DIR = "/content/elihu3tz/els"
OUT_DIR = "/content/reverse"          # els stays untouched
SIG = b"clipy_v1_signature:"
SALT = b"codex_secure_salt_404"
MARKS = ("Custom 'c' Environment", "Bypassed by Codex Security Gate!",
         "Hello from the modified fake 'c' layer demonstration!")

def is_code(b):                       # marshal type byte 'c', with or without FLAG_REF
    if not b or (b[0] & 0x7F) != ord("c"):
        return False
    try:                              # 1 key in 128 leaves that byte looking like 'c' under XOR
        return isinstance(marshal.loads(b), types.CodeType)
    except Exception:                 # still encrypted
        return False

def unwrap(data):
    if not data.startswith(SIG):
        raise ValueError("signature not found")
    body = data[len(SIG):]
    if is_code(body):                 # written by convert_py_to_clipy
        return "plain", body
    key = hashlib.pbkdf2_hmac("sha256", getpass.getpass("password: ").encode(), SALT, 100000)
    body = bytes(b ^ key[i % len(key)] for i, b in enumerate(body))
    if not is_code(body):
        raise ValueError("password does not open this file")
    return "xor", body                # written by encrypt_and_pack_clipy

def strings(code, path="module"):
    for i, c in enumerate(code.co_consts):
        if isinstance(c, types.CodeType):
            yield from strings(c, f"{path}.{c.co_name}")
        elif isinstance(c, str):
            yield f"{path}[{i}]", c

def main():
    with open(os.path.join(ENV_DIR, "test_b64.clipy"), "rb") as f:
        mode, body = unwrap(f.read())
    code = marshal.loads(body)
    print(f"CHNK|unwrap|{mode}|{len(body)} bytes")
    for where, s in strings(code):
        if any(m in s for m in MARKS):
            print(f"CHNK|const|{where}|{s!r}")

    py = os.path.join(ENV_DIR, "test_b64.py")
    mtime = size = 0
    if os.path.exists(py):
        with open(py, "rb") as f:
            src = f.read()
        mtime, size = int(os.path.getmtime(py)), len(src)
        same = compile(src, code.co_filename, "exec") == code
        print(f"CHNK|test_b64.py {'==' if same else '!='} clipy")
    else:
        print("CHNK|test_b64.py|not in " + ENV_DIR)

    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "test_b64.reverse.pyc")
    head = importlib.util.MAGIC_NUMBER + struct.pack("<III", 0, mtime & 0xFFFFFFFF, size & 0xFFFFFFFF)
    with open(out, "wb") as f:
        f.write(head + body)
    with open(out, "rb") as f:
        back = marshal.loads(f.read()[16:]) == code
    print(f"CHNK|reverse pyc|{out}|pyc {'==' if back else '!='} clipy")
    dis.dis(code)

main()
