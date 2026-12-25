# -*- coding: utf-8 -*-
"""Telefondan Stream Deck.  Kompüterdə:  pip install pynput   sonra:  python streamdeck.py"""
import json, secrets, socket, pathlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pynput.keyboard import Controller, Key

# DÜYMƏLƏR: (ad, qısayol, rəng). İstədiyin kimi dəyiş, sonra proqramı yenidən başlat.
PAGES = {
    "Yayım (OBS)": [
        ("Səhnə 1", "ctrl+alt+f1", "#2563eb"), ("Səhnə 2", "ctrl+alt+f2", "#2563eb"),
        ("Səhnə 3", "ctrl+alt+f3", "#2563eb"), ("Yayım başlat/dayandır", "ctrl+alt+f9", "#dc2626"),
        ("Yazma başlat/dayandır", "ctrl+alt+f10", "#dc2626"), ("Mikrofon", "ctrl+alt+f11", "#d97706"),
        ("Musiqi oynat/saxla", "media_play_pause", "#16a34a"), ("Səsi artır", "media_volume_up", "#16a34a"),
        ("Səsi azalt", "media_volume_down", "#16a34a"), ("Səssiz", "media_volume_mute", "#16a34a"),
    ],
    "Montaj (Premiere)": [
        ("Oynat/saxla", "space", "#7c3aed"), ("Kəs", "ctrl+k", "#7c3aed"),
        ("Sil və boşluğu bağla", "shift+delete", "#7c3aed"), ("Geri al", "ctrl+z", "#475569"),
        ("Təkrarla", "ctrl+shift+z", "#475569"), ("Yadda saxla", "ctrl+s", "#475569"),
        ("Eksport", "ctrl+m", "#be185d"), ("Alət: seçim", "v", "#0f766e"), ("Alət: ülgüc", "c", "#0f766e"),
    ],
    "Ümumi": [
        ("Kopyala", "ctrl+c", "#475569"), ("Yapışdır", "ctrl+v", "#475569"),
        ("Ekran şəkli", "cmd+shift+s", "#0f766e"), ("Pəncərə dəyiş", "alt+tab", "#2563eb"),
        ("Masaüstü", "cmd+d", "#2563eb"),
    ],
}
PORT = 8765
TOKEN_FILE = pathlib.Path(__file__).with_name("streamdeck_token.txt")
if not TOKEN_FILE.exists():
    TOKEN_FILE.write_text(secrets.token_hex(3))
TOKEN = TOKEN_FILE.read_text().strip()
kb = Controller()

def press(combo):
    keys = [getattr(Key, p, p) for p in combo.split("+")]
    done = []
    try:
        for k in keys:
            kb.press(k); done.append(k)
    finally:
        for k in reversed(done):
            kb.release(k)

HTML = """<!doctype html><html lang="az"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">
<title>Deck</title><style>
html,body{margin:0;height:100%;background:#000;color:#fff;font:600 15px system-ui,sans-serif;user-select:none;touch-action:manipulation}
body{display:flex;flex-direction:column;box-sizing:border-box;padding:env(safe-area-inset-top) 6px env(safe-area-inset-bottom)}
nav{display:flex;gap:6px;padding:6px 0}nav button{flex:1;background:#1f1f23;padding:10px 4px}
nav button.on{background:#fff;color:#000}
button{border:0;border-radius:14px;color:inherit;font:inherit}
main{flex:1;min-height:0;display:grid;gap:8px;padding-bottom:6px;grid-template-columns:repeat(2,1fr);grid-auto-rows:1fr}
@media(orientation:landscape){main{grid-template-columns:repeat(4,1fr)}}
main button:active{filter:brightness(1.7);transform:scale(.96)}
</style><nav id="n"></nav><main id="m"></main><script>
const P=__PAGES__,T="__TOKEN__";
function show(name){
 m.replaceChildren(...P[name].map(([label,,color],i)=>{const b=document.createElement("button");
  b.textContent=label;b.style.background=color;
  b.onclick=()=>{navigator.vibrate&&navigator.vibrate(30);
   fetch("/press?t="+T,{method:"POST",body:JSON.stringify([name,i])})
   .then(r=>{if(!r.ok)throw 0;document.title="Deck"}).catch(()=>alert("Kompüterlə əlaqə yoxdur"))};
  return b}));
 [...n.children].forEach(b=>b.className=b.textContent===name?"on":"")}
Object.keys(P).forEach(k=>{const b=document.createElement("button");b.textContent=k;b.onclick=()=>show(k);n.append(b)});
const f=document.createElement("button");f.textContent="⛶";f.style.flex="0 0 48px";
f.onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
show(Object.keys(P)[0]);n.append(f);
</script></html>"""

class H(BaseHTTPRequestHandler):
    def ok(self):
        return self.path.endswith("?t=" + TOKEN)

    def send(self, code, body=b""):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.ok():
            return self.send(403)
        page = HTML.replace("__PAGES__", json.dumps(PAGES)).replace("__TOKEN__", TOKEN)
        self.send(200, page.encode())

    def do_POST(self):
        if not (self.ok() and self.path.startswith("/press")):
            return self.send(403)
        try:
            name, i = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            press(PAGES[name][i][1])   # yalnız siyahıdakı düymələr işləyir
            self.send(200)
        except Exception as e:
            print("Xəta:", e)
            self.send(400)

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), H)
    print("Telefonun brauzerində bu ünvanlardan birini aç (Bluetooth ünvanı adətən 192.168.44.x):")
    for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
        print(f"   http://{ip}:{PORT}/?t={TOKEN}")
    server.serve_forever()
