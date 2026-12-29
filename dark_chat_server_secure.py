import os
import json
import hmac
import secrets
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8000"))
DARK_PASSWORD = os.environ.get("DARK_PASSWORD", "")
SHANX_PASSWORD = os.environ.get("SHANX_PASSWORD", "")

if not DARK_PASSWORD or not SHANX_PASSWORD:
    raise RuntimeError("Set DARK_PASSWORD and SHANX_PASSWORD in the hosting service environment variables.")

messages = []
sessions = {}
lock = threading.Lock()

PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DARK CHAT</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#090711;color:#fff;font-family:Tahoma,Arial}
header{padding:18px 6%;border-bottom:1px solid #ffffff22;display:flex;justify-content:space-between}
.logo{font-size:30px;font-weight:bold;color:#c084fc;letter-spacing:4px}
main{max-width:720px;margin:35px auto;padding:15px}
.panel{background:#171321;border:1px solid #843fba;border-radius:18px;padding:25px;box-shadow:0 0 35px #8b35d522}
h1{color:#c084fc;text-align:center}
input{width:100%;padding:14px;margin:8px 0;background:#0c0a13;border:1px solid #49315d;border-radius:9px;color:white}
button{padding:13px 18px;border:0;border-radius:9px;background:linear-gradient(110deg,#7625bd,#ad55ed);color:white;font-weight:bold;cursor:pointer}
.wide{width:100%;margin-top:10px}
#messages{height:340px;overflow:auto;background:#0c0a13;border-radius:12px;padding:12px;margin:16px 0}
.msg{background:#29203b;border-right:3px solid #b36cff;padding:11px;border-radius:8px;margin:9px 0;overflow-wrap:anywhere}
.msg b{display:block;color:#d5a8ff;margin-bottom:5px}.msg small{display:block;color:#999;margin-top:6px;font-size:10px}
.row{display:flex;gap:8px}.row input{flex:1;min-width:0}
.actions{display:flex;gap:8px;justify-content:center;margin-top:12px;flex-wrap:wrap}
#notice{color:#ff9999;text-align:center;min-height:22px}.hidden{display:none}
.hint{color:#aaa;text-align:center;font-size:12px;line-height:1.8}
</style></head><body>
<header><div class="logo">DARK</div><span>الدردشة الخاصة | PRIVATE CHAT</span></header>
<main>
<section class="panel" id="login">
<h1>DARK ELITE</h1><p class="hint">سجّل الدخول للانضمام إلى الدردشة</p>
<input id="username" placeholder="اسم المستخدم: DARK أو SHANX" autocomplete="username">
<input id="password" type="password" placeholder="كلمة المرور" autocomplete="current-password">
<button class="wide" onclick="loginUser()">LOGIN | تسجيل الدخول</button><div id="notice"></div>
</section>
<section class="panel hidden" id="chat">
<h1>الدردشة الخاصة</h1><p class="hint" id="welcome"></p>
<div id="messages"></div>
<div class="row"><input id="message" placeholder="اكتب رسالتك..." onkeydown="if(event.key==='Enter')sendMessage()"><button onclick="sendMessage()">إرسال</button></div>
<div class="actions"><button onclick="logout()">LOGOUT | خروج</button></div>
<p class="hint">لا تشارك رابط الدردشة أو كلمة مرورك مع الآخرين.</p>
</section></main>
<script>
let token="",user="",lastCount=-1;
async function api(path, options={}){
 options.headers={...(options.headers||{}),...(token?{"Authorization":"Bearer "+token}:{})};
 return fetch(path,options);
}
async function loginUser(){
 const u=document.getElementById("username").value.trim().toUpperCase();
 const p=document.getElementById("password").value;
 const notice=document.getElementById("notice");
 try{
  const r=await fetch("/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user:u,password:p})});
  const d=await r.json();
  if(!r.ok)throw new Error(d.error||"تعذر تسجيل الدخول");
  token=d.token;user=u;
  document.getElementById("login").classList.add("hidden");
  document.getElementById("chat").classList.remove("hidden");
  document.getElementById("welcome").textContent="أهلاً بك يا "+user;
  notice.textContent="";lastCount=-1;refresh();
 }catch(e){notice.textContent=e.message}
}
async function refresh(){
 if(!token)return;
 try{
  const r=await api("/messages");if(!r.ok)return;
  const data=await r.json(),box=document.getElementById("messages");
  if(data.length!==lastCount){
   box.replaceChildren();
   data.forEach(m=>{
    const item=document.createElement("div");item.className="msg";
    const name=document.createElement("b");name.textContent=m.user;
    const body=document.createElement("div");body.textContent=m.text;
    const time=document.createElement("small");time.textContent=m.time;
    item.append(name,body,time);box.appendChild(item);
   });
   box.scrollTop=box.scrollHeight;lastCount=data.length;
  }
 }catch(e){}
}
async function sendMessage(){
 const input=document.getElementById("message"),text=input.value.trim();
 if(!text||!token)return;input.value="";
 const r=await api("/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text})});
 if(!r.ok){alert("تعذر إرسال الرسالة");return}
 lastCount=-1;refresh();
}
async function logout(){
 if(token){try{await api("/logout",{method:"POST"})}catch(e){}}
 token="";user="";
 document.getElementById("chat").classList.add("hidden");
 document.getElementById("login").classList.remove("hidden");
 document.getElementById("password").value="";
}
setInterval(refresh,1500);
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, content_type="application/json; charset=utf-8"):
        raw = data if isinstance(data, bytes) else data.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def body(self):
        size = int(self.headers.get("Content-Length", "0"))
        if size > 5000:
            raise ValueError("request too large")
        return json.loads(self.rfile.read(size) or b"{}")

    def current_user(self):
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return None
        token = auth[7:]
        with lock:
            return sessions.get(token)

    def do_GET(self):
        if self.path == "/":
            self.reply(200, PAGE, "text/html; charset=utf-8")
        elif self.path == "/messages":
            user = self.current_user()
            if not user:
                self.reply(401, '{"error":"unauthorized"}')
                return
            with lock:
                data = json.dumps(messages, ensure_ascii=False)
            self.reply(200, data)
        else:
            self.reply(404, '{"error":"not found"}')

    def do_POST(self):
        try:
            payload = self.body()
        except Exception:
            self.reply(400, '{"error":"bad request"}')
            return

        if self.path == "/login":
            user = str(payload.get("user", "")).upper()
            password = str(payload.get("password", ""))
            expected = DARK_PASSWORD if user == "DARK" else SHANX_PASSWORD if user == "SHANX" else ""
            if not expected or not hmac.compare_digest(password, expected):
                self.reply(401, json.dumps({"error":"اسم المستخدم أو كلمة المرور غير صحيحة"}, ensure_ascii=False))
                return
            token = secrets.token_urlsafe(32)
            with lock:
                sessions[token] = user
            self.reply(200, json.dumps({"token":token}))
        elif self.path == "/send":
            user = self.current_user()
            text = str(payload.get("text", "")).strip()
            if not user:
                self.reply(401, '{"error":"unauthorized"}')
                return
            if not text:
                self.reply(400, '{"error":"empty message"}')
                return
            with lock:
                messages.append({"user":user,"text":text[:1000],"time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
                del messages[:-500]
            self.reply(200, '{"ok":true}')
        elif self.path == "/logout":
            auth = self.headers.get("Authorization", "")
            token = auth[7:] if auth.startswith("Bearer ") else ""
            with lock:
                sessions.pop(token, None)
            self.reply(200, '{"ok":true}')
        else:
            self.reply(404, '{"error":"not found"}')

    def log_message(self, fmt, *args):
        pass

if __name__ == "__main__":
    print(f"DARK CHAT listening on port {PORT}")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
