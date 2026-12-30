"""Web remote + JSON API (stdlib only). Optional token via GRENSTATION_TOKEN."""
from __future__ import annotations
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .app import GrenStation

REMOTE_HTML = """<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>GrenStation Remote</title><style>
body{font-family:system-ui;background:linear-gradient(#ffd9c2,#ffb3c6);color:#3c1428;margin:0;padding:16px}
h1{margin:4px 0}button{background:#fff6ea;border:3px solid #ffbd41;padding:16px;font-size:20px;
font-weight:700;width:31%;margin:1%;cursor:pointer}button:active{background:#ff5810;color:#fff}
#now{background:#1f2a37;color:#ffd9c2;padding:14px;font-size:18px}
.chan{width:98%;text-align:left;font-size:17px;padding:12px}</style></head><body>
<h1>🦊 GrenStation</h1><div id=now>Loading…</div>
<button onclick="post('/api/channel/down')">CH −</button>
<button onclick="tune(3)">GUIDE</button>
<button onclick="post('/api/channel/up')">CH +</button>
<button onclick="post('/api/pause')">⏯</button>
<button onclick="vol(-5)">VOL −</button>
<button onclick="vol(5)">VOL +</button>
<div id=list></div><script>
const tok=new URLSearchParams(location.search).get('token')||'';
const H={'Content-Type':'application/json','X-GrenStation-Token':tok};
async function post(p,b={}){await fetch(p,{method:'POST',headers:H,body:JSON.stringify(b)});load()}
function tune(n){post('/api/tune',{channel:n})}
function vol(d){post('/api/volume',{delta:d})}
async function load(){
 const s=await(await fetch('/api/status',{headers:H})).json();
 now.textContent='CH '+s.channel+' '+s.name+' — '+s.now+(s.next?'  •  Next: '+s.next:'');
 const g=await(await fetch('/api/guide',{headers:H})).json();
 list.innerHTML=g.map(c=>`<button class=chan onclick="tune(${c.number})">${c.number} ${c.name} — ${c.now}</button>`).join('');
}
load();setInterval(load,10000);
</script></body></html>"""

def make_handler(station: GrenStation, token: str = ""):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _auth(self) -> bool:
            return not token or self.headers.get("X-GrenStation-Token") == token
        def _json(self, obj, code=200):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            if self.path == "/":
                body = REMOTE_HTML.encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers(); self.wfile.write(body); return
            if not self._auth():
                return self._json({"error": "bad token"}, 401)
            if self.path == "/api/status":
                return self._json(station.status())
            if self.path == "/api/guide":
                return self._json(station.guide_data())
            return self._json({"error": "not found"}, 404)
        def do_POST(self):
            if not self._auth():
                return self._json({"error": "bad token"}, 401)
            try:
                n = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(n) or b"{}")
                if self.path == "/api/tune":
                    return self._json(station.tune(int(body["channel"])))
                if self.path == "/api/channel/up":
                    return self._json(station.step(1))
                if self.path == "/api/channel/down":
                    return self._json(station.step(-1))
                if self.path == "/api/pause":
                    station.player.pause_toggle(); station.paused = not station.paused
                    return self._json(station.status())
                if self.path == "/api/volume":
                    station.volume = station.player.set_volume(
                        station.volume + int(body.get("delta", 0)))
                    return self._json(station.status())
                if self.path == "/api/rebuild":
                    station.rebuild(); return self._json({"ok": True})
            except Exception as e:
                return self._json({"error": str(e)}, 400)
            return self._json({"error": "not found"}, 404)
    return Handler

def serve(station: GrenStation, host: str = "0.0.0.0", port: int = 4243):
    token = os.environ.get("GRENSTATION_TOKEN", "")
    server = ThreadingHTTPServer((host, port), make_handler(station, token))
    print(f"GrenStation remote: http://{host}:{port}/")
    server.serve_forever()
