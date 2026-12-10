# A tiny language server for the tests: answers "echo" with its params,
# "fail" with an error; on "ask" it asks the client for configuration and
# reports the answer as a "got" notification. FAKE_BUSY_MS: it sleeps that
# long before reading anything (a busy server); "doc" notifications' "v"
# are kept, and "seen" answers them.
import json, os, sys, time

seen = []
if os.environ.get("FAKE_BUSY_MS"): time.sleep(int(os.environ["FAKE_BUSY_MS"]) / 1000.0)

inp, out = sys.stdin.buffer, sys.stdout.buffer

def send(m):
    body = json.dumps(m).encode("utf-8")
    out.write(b"Content-Length: %d\r\n\r\n" % len(body) + body)
    out.flush()

while True:
    size = None
    while True:
        line = inp.readline()
        if not line: sys.exit(0)
        line = line.strip()
        if not line: break
        if line.lower().startswith(b"content-length:"): size = int(line.split(b":")[1])
    m = json.loads(inp.read(size).decode("utf-8"))
    method = m.get("method")
    sys.stderr.write("got %s\n" % method); sys.stderr.flush()
    if method == "echo": send({"jsonrpc": "2.0", "id": m["id"], "result": m["params"]})
    elif method == "fail": send({"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": "no"}})
    elif method == "ask": send({"jsonrpc": "2.0", "id": "s1", "method": "workspace/configuration", "params": {"items": [{}, {}]}})
    elif method == "env": send({"jsonrpc": "2.0", "id": m["id"], "result": os.environ.get(m["params"]["name"])})
    elif "id" in m and method is None: send({"jsonrpc": "2.0", "method": "got", "params": {"answer": m.get("result"), "error": m.get("error")}})
    elif method == "doc": seen.append(m["params"]["v"])
    elif method == "seen": send({"jsonrpc": "2.0", "id": m["id"], "result": seen})
    elif method == "exit": sys.exit(0)