# A tiny language server for the tests: answers "echo" with its params,
# "fail" with an error; on "ask" it asks the client for configuration and
# reports the answer as a "got" notification.
import json, os, sys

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
    elif method == "exit": sys.exit(0)