# ports.py — owner 18:44: "נסה להגדיר דרך port444 וport404 כmounting points"
# For each port: mounting point dir; TCP to github.com:<port> (channel.x uses github.com:444);
# git ls-remote over it (as channel.x, 24 s); local: serve <els> on 127.0.0.1:<port>
# (<host> of srcAsdk is undefined, 127.0.0.1 is this run's choice) and GET /gate/channel.x.
import sys; sys.stdout.reconfigure(encoding="utf-8")
import hashlib, http.server, os, socket, subprocess, sys, threading, urllib.request, functools
els = sys.argv[1]
want = hashlib.sha256(open(os.path.join(els, "gate", "channel.x"), "rb").read()).hexdigest()
for p in (444, 404):
    mp = os.path.join(els, "mnt", "port%d" % p); os.makedirs(mp, exist_ok=True)
    try: socket.create_connection(("github.com", p), timeout=10).close(); tcp = 0
    except Exception as e: tcp = 124 if isinstance(e, socket.timeout) else 125
    try: g = subprocess.run(["git", "-c", "http.followRedirects=false", "ls-remote", "https://github.com:%d/elihu3tz/ring_of_alefbet.git" % p, "HEAD"], capture_output=True, timeout=24).returncode
    except subprocess.TimeoutExpired: g = 124
    try:
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=els)
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", p), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
        b = urllib.request.urlopen("http://127.0.0.1:%d/gate/channel.x" % p, timeout=10).read(); srv.shutdown()
        open(os.path.join(mp, "channel.x"), "wb").write(b)
        loc = 0 if hashlib.sha256(b).hexdigest() == want else 125
    except Exception as e:
        loc = 125; print("CHNK|owner|all|ports|%d|local_error|%s" % (p, type(e).__name__))
    print("CHNK|owner|all|ports|mount_point|TCP/%d|dir=%s|github_tcp_exit=%d|git_ls_remote_exit=%d|local_127.0.0.1_get_exit=%d" % (p, mp, tcp, g, loc))
