
import os
import json
import time
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8000"))
ADMIN_USER = "DARK1"
ADMIN_PASSWORD = "DARKK"

users = {ADMIN_USER}
sessions = {}
notifications = {}
lock = threading.Lock()

PAGE = r'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DARK BREACH</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#050505;color:white;font-family:Arial;min-height:100vh}
#app{min-height:100vh;display:flex;align-items:center;justify-content:center;
padding:20px;background:radial-gradient(circle,#310000,#050505 70%)}
.screen{display:none;width:100%;max-width:700px;text-align:center}
.screen.active{display:block;animation:show .5s}
@keyframes show{from{opacity:0;transform:translateY(15px)}to{opacity:1;transform:none}}
.logo{font-size:clamp(38px,9vw,65px);color:#ff2020;
text-shadow:0 0 25px red;letter-spacing:3px;font-weight:bold}
h2{color:#ff3030}
input,button,textarea{font:inherit;border-radius:8px;padding:13px}
input,textarea{background:#151515;border:1px solid #692020;color:white;width:100%;margin:7px 0}
button{background:#a00000;border:1px solid red;color:white;cursor:pointer;margin:5px}
button:hover{background:#e00000}
.panel{background:#101010;border:1px solid #4b1111;border-radius:13px;padding:17px;margin:15px 0;text-align:right}
.member{display:flex;justify-content:space-between;gap:8px;align-items:center;
border-bottom:1px solid #292929;padding:10px 0;flex-wrap:wrap}
.online{color:#36e889}.offline{color:#999}
.bar{height:12px;background:#300;border-radius:20px;overflow:hidden;margin:25px 0}
.progress{height:100%;width:0;background:#f22;transition:width .15s}
#toast{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);
background:#250808;border:1px solid red;padding:13px 20px;border-radius:10px;
display:none;z-index:10;max-width:90%;text-align:center}
.small{font-size:12px;color:#888}
</style>
</head>
<body>
<div id="app">

<section id="login" class="screen active">
 <div class="logo">DARK BREACH</div>
 <h2>تسجيل الدخول</h2>
 <input id="username" placeholder="اسم المستخدم" maxlength="24">
 <input id="adminCode" type="password" placeholder="رمز الإدارة (للمدير فقط)">
 <button onclick="login()">دخول</button>
 <p id="loginError" class="small"></p>
</section>

<section id="home" class="screen">
 <div class="logo">DARK BREACH</div>
 <h2 id="welcome"></h2>
 <button onclick="startExperience()">اضغط للبدء</button>
 <div id="adminArea" style="display:none">
  <div class="panel">
   <h2>ADMIN CONTROL</h2>
   <p>لوحة إدارة DARK BREACH</p>
   <h3>إضافة عضو</h3>
   <input id="newUser" placeholder="اسم المستخدم الجديد" maxlength="24">
   <button onclick="addUser()">إضافة عضو</button>
   <h3>الأعضاء وحالة الاتصال</h3>
   <div id="members">جاري التحميل...</div>
   <h3>إرسال إشعار</h3>
   <input id="targetUser" placeholder="اسم العضو">
   <textarea id="noticeText" placeholder="اكتب رسالتك هنا" rows="3"></textarea>
   <button onclick="sendNotice()">إرسال الإشعار</button>
   <p id="adminResult" class="small"></p>
  </div>
 </div>
 <button onclick="logout()">تسجيل الخروج</button>
</section>

<section id="loading" class="screen">
 <div class="logo">SYSTEM</div>
 <h2 id="status">تهيئة النظام...</h2>
 <div class="bar"><div class="progress" id="progress"></div></div>
 <div id="percent">0%</div>
</section>

<section id="hacked" class="screen">
 <div class="logo">⚠</div>
 <h1 style="color:red;font-size:48px">تم تهكيرك!</h1>
 <h2>تم جمع معلوماتك!</h2>
</section>

</div>
<div id="toast"></div>

<script>
let token="", me="", isAdmin=false, pingTimer=null, adminTimer=null;
const $=id=>document.getElementById(id);

function show(id){
 document.querySelectorAll(".screen").forEach(x=>x.classList.remove("active"));
 $(id).classList.add("active");
}
async function api(path,data){
 const r=await fetch(path,{
  method:"POST",
  headers:{"Content-Type":"application/json"},
  body:JSON.stringify(data)
 });
 return await r.json();
}
function toast(message){
 $("toast").textContent=message;
 $("toast").style.display="block";
 setTimeout(()=>$("toast").style.display="none",4000);
}
async function login(){
 const username=$("username").value.trim();
 const password=$("adminCode").value;
 $("loginError").textContent="";
 if(!username){$("loginError").textContent="اكتب اسم المستخدم";return}
 const result=await api("/api/login",{username,password});
 if(!result.ok){$("loginError").textContent=result.error;return}
 token=result.token;me=result.username;isAdmin=result.admin;
 $("welcome").textContent="مرحباً "+me;
 $("adminArea").style.display=isAdmin?"block":"none";
 show("home");
 ping();
 pingTimer=setInterval(ping,5000);
 if(isAdmin){loadMembers();adminTimer=setInterval(loadMembers,5000)}
}
async function ping(){
 if(!token)return;
 const r=await api("/api/ping",{token});
 if(!r.ok){logoutLocal();return}
 (r.notifications||[]).forEach(n=>toast("رسالة من الإدارة: "+n.message));
}
async function loadMembers(){
 if(!token||!isAdmin)return;
 const r=await api("/api/members",{token});
 if(!r.ok)return;
 const box=$("members");box.replaceChildren();
 r.members.forEach(m=>{
  const row=document.createElement("div");row.className="member";
  const info=document.createElement("span");
  info.textContent=m.username+" — ";
  const status=document.createElement("span");
  status.className=m.online?"online":"offline";
  status.textContent=m.online?"● متصل الآن":"● غير متصل";
  const last=document.createElement("span");
  last.className="small";
  last.textContent=m.online?"نشط":("آخر ظهور: "+m.last_seen);
  const del=document.createElement("button");
  del.textContent="حذف";
  del.onclick=()=>removeUser(m.username);
  row.append(info,status,last);
  if(m.username!=="DARK1")row.append(del);
  box.append(row);
 });
}
async function addUser(){
 const username=$("newUser").value.trim();
 const r=await api("/api/add",{token,username});
 $("adminResult").textContent=r.message||r.error;
 if(r.ok){$("newUser").value="";loadMembers()}
}
async function removeUser(username){
 if(!confirm("حذف العضو "+username+"؟"))return;
 const r=await api("/api/remove",{token,username});
 $("adminResult").textContent=r.message||r.error;
 loadMembers();
}
async function sendNotice(){
 const username=$("targetUser").value.trim();
 const message=$("noticeText").value.trim();
 const r=await api("/api/notify",{token,username,message});
 $("adminResult").textContent=r.message||r.error;
 if(r.ok)$("noticeText").value="";
}
function startExperience(){
 show("loading");
 let p=0;
 const statuses=["تهيئة النظام...","فحص تجريبي...","تحميل المؤثرات...","جاري تجهيز المفاجأة...","اكتمل التحميل..."];
 const timer=setInterval(()=>{
  p++;
  $("progress").style.width=p+"%";
  $("percent").textContent=p+"%";
  $("status").textContent=statuses[Math.min(4,Math.floor(p/20))];
  if(p>=100){clearInterval(timer);setTimeout(()=>show("hacked"),700)}
 },55);
}
async function logout(){
 if(token)await api("/api/logout",{token});
 logoutLocal();
}
function logoutLocal(){
 token="";me="";isAdmin=false;
 clearInterval(pingTimer);clearInterval(adminTimer);
 show("login");
}
</script>
</body>
</html>'''

def reply(handler, data, status=200):
    raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(raw)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(raw)

class Handler(BaseHTTPRequestHandler):
    def read_data(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 12000:
            return {}
        try:
            return json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return {}

    def get_session(self, data):
        token = str(data.get("token", ""))
        with lock:
            session = sessions.get(token)
            if session:
                session["last"] = time.time()
                return session
        return None

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        raw = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        data = self.read_data()
        path = self.path

        if path == "/api/login":
            username = str(data.get("username", "")).strip()[:24]
            password = str(data.get("password", ""))
            if not username:
                reply(self, {"ok": False, "error": "اسم المستخدم مطلوب"})
                return
            with lock:
                if username == ADMIN_USER:
                    if not secrets.compare_digest(password, ADMIN_PASSWORD):
                        reply(self, {"ok": False, "error": "رمز الإدارة غير صحيح"})
                        return
                elif username not in users:
                    reply(self, {"ok": False, "error": "هذا اليوزر غير مسموح له بالدخول"})
                    return
                token = secrets.token_urlsafe(32)
                sessions[token] = {"username": username, "last": time.time()}
                notifications.setdefault(username, [])
            reply(self, {"ok": True, "token": token, "username": username,
                         "admin": username == ADMIN_USER})
            return

        session = self.get_session(data)
        if not session:
            reply(self, {"ok": False, "error": "انتهت الجلسة، سجل الدخول مجدداً"})
            return

        username = session["username"]

        if path == "/api/ping":
            with lock:
                notes = notifications.get(username, [])
                notifications[username] = []
            reply(self, {"ok": True, "notifications": notes})
            return

        if path == "/api/logout":
            with lock:
                sessions.pop(str(data.get("token", "")), None)
            reply(self, {"ok": True})
            return

        if username != ADMIN_USER:
            reply(self, {"ok": False, "error": "غير مصرح"})
            return

        if path == "/api/members":
            now = time.time()
            with lock:
                result = []
                for name in sorted(users):
                    last = max(
                        [s["last"] for s in sessions.values()
                         if s["username"] == name],
                        default=0
                    )
                    online = bool(last and now - last < 18)
                    if last:
                        age = max(0, int(now-last))
                        last_seen = "قبل " + str(age) + " ثانية"
                    else:
                        last_seen = "لم يسجل الدخول بعد"
                    result.append({"username": name, "online": online,
                                   "last_seen": last_seen})
            reply(self, {"ok": True, "members": result})
            return

        if path == "/api/add":
            name = str(data.get("username", "")).strip()[:24]
            if not name or name == ADMIN_USER:
                reply(self, {"ok": False, "error": "اسم غير صالح"})
                return
            with lock:
                if name in users:
                    reply(self, {"ok": False, "error": "العضو موجود بالفعل"})
                    return
                users.add(name)
                notifications.setdefault(name, [])
            reply(self, {"ok": True, "message": "تمت إضافة العضو"})
            return

        if path == "/api/remove":
            name = str(data.get("username", "")).strip()
            if name == ADMIN_USER:
                reply(self, {"ok": False, "error": "لا يمكن حذف المدير"})
                return
            with lock:
                users.discard(name)
                notifications.pop(name, None)
                for key in list(sessions):
                    if sessions[key]["username"] == name:
                        del sessions[key]
            reply(self, {"ok": True, "message": "تم حذف العضو"})
            return

        if path == "/api/notify":
            name = str(data.get("username", "")).strip()
            message = str(data.get("message", "")).strip()[:500]
            with lock:
                if name not in users or name == ADMIN_USER:
                    reply(self, {"ok": False, "error": "العضو غير موجود"})
                    return
                if not message:
                    reply(self, {"ok": False, "error": "اكتب رسالة أولاً"})
                    return
                notifications.setdefault(name, []).append({
                    "message": message, "time": time.time()
                })
            reply(self, {"ok": True, "message": "تم إرسال الإشعار"})
            return

        reply(self, {"ok": False, "error": "طلب غير معروف"}, 404)

    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
print("DARK BREACH 3.0 is running")
server.serve_forever()
