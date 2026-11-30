"""Tiny stdio MCP client for the KiCad MCP server.
usage: kc.py list [regex]            -> tool names (+ schema when regex given with --schema)
       kc.py call calls.json         -> run [{"name":..,"arguments":{..}}, ...] in one server session
"""
import json, os, re, subprocess, sys, threading

SERVER = os.path.expanduser(r"~\KiCAD-MCP-Server\dist\index.js")
ENV = dict(os.environ,
           PYTHONPATH=r"C:\Program Files\KiCad\10.0\lib\python3\dist-packages",
           KICAD_PYTHON=r"C:\Program Files\KiCad\10.0\bin\python.exe",
           NODE_ENV="production", LOG_LEVEL="error")


class Client:
    def __init__(self):
        self.p = subprocess.Popen(["node", SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, env=ENV, text=True, encoding="utf-8", bufsize=1)
        self.id = 0
        self.req("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                "clientInfo": {"name": "kc", "version": "1"}})
        self.note("notifications/initialized")

    def note(self, method, params=None):
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}}) + "\n")
        self.p.stdin.flush()

    def req(self, method, params=None):
        self.id += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.id, "method": method, "params": params or {}}) + "\n")
        self.p.stdin.flush()
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("server closed")
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            if msg.get("id") == self.id:
                return msg.get("result", msg.get("error"))

    def close(self):
        try:
            self.p.stdin.close()
            self.p.terminate()
        except Exception:
            pass


sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main():
    c = Client()
    try:
        if sys.argv[1] == "list":
            tools, cur = [], None
            while True:
                r = c.req("tools/list", {"cursor": cur} if cur else {})
                tools += r["tools"]
                cur = r.get("nextCursor")
                if not cur:
                    break
            pat = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
            schema = "--schema" in sys.argv
            for t in tools:
                if pat and not pat.search(t["name"]):
                    continue
                if schema:
                    print(t["name"], "::", (t.get("description") or "")[:300])
                    print("   ", json.dumps(t["inputSchema"].get("properties", {}))[:1800])
                    print("    required:", t["inputSchema"].get("required"))
                else:
                    print(t["name"])
        else:
            calls = json.load(open(sys.argv[2], encoding="utf-8"))
            lim = int(sys.argv[3]) if len(sys.argv) > 3 else 600
            for call in calls:
                r = c.req("tools/call", {"name": call["name"], "arguments": call.get("arguments", {})})
                txt = " ".join(x.get("text", "") for x in (r.get("content") or [])) if isinstance(r, dict) else str(r)
                flag = "ERR" if isinstance(r, dict) and r.get("isError") else "ok"
                print("[%s] %s: %s" % (flag, call["name"], txt[:lim].replace("\n", " ")))
    finally:
        c.close()


main()
