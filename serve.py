import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

import day1
from office import TOOLS, Office

PORT, ADMIN = int(sys.argv[1]), sys.argv[2]
state = dict(env=None, steps=0)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n) or b"{}")
        admin = self.headers.get("X-Admin") == ADMIN
        env = state["env"]
        if self.path == "/reset" and admin:
            env = state["env"] = Office(day1, body.get("seed", 0), body.get("load", 1))
            state["steps"] = 0
            out = dict(obs=env.reset())
        elif self.path == "/info":
            out = dict(workspace=day1.WORKSPACE, tools={k: dict(args=v["args"], doc=v["doc"], minutes=v["cost"]) for k, v in TOOLS.items()})
        elif self.path == "/step" and env:
            obs, r, done, _ = env.step(body)
            state["steps"] += 1
            out = dict(obs=obs)
            if admin:
                out["reward"] = r
        elif self.path == "/admin" and admin and env:
            out = dict(score=env.score(), steps=state["steps"], now=env.s["now"], done=env.s["done"], ledger=env.s["ledger"],
                       trace=env.s["trace"], sent=env.s["sent"], digest=env.digest())
        else:
            out = dict(error="not available")
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


HTTPServer(("127.0.0.1", PORT), H).serve_forever()
