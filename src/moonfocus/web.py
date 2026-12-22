"""本地网页界面：标准库 http.server，零额外依赖。

Local web UI served with the standard library only.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from .pack import CharacterPack
from .timer import PomodoroTimer

PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MoonFocus · 月亮专注</title>
<style>
  body { margin:0; min-height:100vh; display:flex; align-items:center; justify-content:center;
         background:linear-gradient(180deg,#10142c,#1a2044); color:#f2eedd;
         font-family:system-ui,"PingFang SC","Microsoft YaHei",sans-serif; }
  .card { text-align:center; padding:32px 40px; }
  img { width:220px; height:220px; object-fit:contain; }
  #phase { font-size:20px; color:#c9d2f2; margin-top:8px; }
  #time { font-size:72px; font-weight:700; letter-spacing:2px; margin:4px 0; }
  #reminder { min-height:24px; color:#f0cd78; }
  #count { color:#9aa7d0; font-size:14px; margin:8px 0 18px; }
  button { font-size:16px; padding:10px 22px; margin:0 6px; border:0; border-radius:999px;
           background:#f0cd78; color:#23233a; cursor:pointer; }
  button.secondary { background:transparent; color:#c9d2f2; border:1px solid #4a5680; }
</style>
</head>
<body>
<div class="card">
  <img id="char" src="/char/idle.png" alt="角色">
  <div id="phase">准备开始</div>
  <div id="time">25:00</div>
  <div id="reminder"></div>
  <div id="count"></div>
  <button id="toggle">开始专注</button>
  <button class="secondary" id="skip">跳过</button>
  <button class="secondary" id="reset">重置</button>
</div>
<script>
const PHASE_TEXT = {idle:"准备开始", focus:"专注中，角色陪你一起工作",
                    break:"休息一下", done:"一轮完成，太棒了 🎉"};
let lastState = "";
async function act(name){ await fetch("/api/"+name,{method:"POST"}); refresh(); }
document.getElementById("toggle").onclick = () =>
  act(document.getElementById("toggle").dataset.action || "start");
document.getElementById("skip").onclick = () => act("skip");
document.getElementById("reset").onclick = () => act("reset");
async function refresh(){
  const s = await (await fetch("/api/state")).json();
  const mm = String(Math.floor(s.remaining_seconds/60)).padStart(2,"0");
  const ss = String(Math.floor(s.remaining_seconds%60)).padStart(2,"0");
  document.getElementById("time").textContent = mm+":"+ss;
  document.getElementById("phase").textContent = PHASE_TEXT[s.phase] || s.phase;
  document.getElementById("reminder").textContent = s.water_reminder || "";
  document.getElementById("count").textContent =
    s.completed_focus ? "已完成 "+s.completed_focus+" 个番茄 🍅" : "";
  const btn = document.getElementById("toggle");
  btn.textContent = s.running ? "暂停" : (s.phase==="idle"||s.phase==="done" ? "开始专注" : "继续");
  btn.dataset.action = s.running ? "pause" : "start";
  if (s.character_state !== lastState){
    lastState = s.character_state;
    document.getElementById("char").src = "/char/"+s.character_state+".png";
  }
  document.title = mm+":"+ss+" · MoonFocus";
}
refresh(); setInterval(refresh, 500);
</script>
</body>
</html>
"""


def make_handler(timer: PomodoroTimer, pack: CharacterPack):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # 安静一点
            pass

        def _send(self, code, body: bytes, content_type: str):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj):
            self._send(200, json.dumps(obj, ensure_ascii=False).encode(), "application/json")

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/":
                self._send(200, PAGE.encode(), "text/html; charset=utf-8")
            elif path == "/api/state":
                state = timer.snapshot()
                state["character"] = pack.describe()
                self._json(state)
            elif path.startswith("/char/") and path.endswith(".png"):
                state = path[len("/char/"):-len(".png")]
                self._send(200, pack.image_bytes(state), "image/png")
            else:
                self._send(404, b"not found", "text/plain")

        def do_POST(self):
            path = urlparse(self.path).path
            actions = {
                "/api/start": timer.start,
                "/api/pause": timer.pause,
                "/api/reset": timer.reset,
                "/api/skip": timer.skip,
            }
            if path in actions:
                actions[path]()
                self._json(timer.snapshot())
            else:
                self._send(404, b"not found", "text/plain")

    return Handler


def serve(timer: PomodoroTimer, pack: CharacterPack, host: str = "127.0.0.1",
          port: int = 8765) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(timer, pack))
