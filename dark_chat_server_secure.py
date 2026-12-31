
import os
import json
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8000"))

ADMIN_USER = "DARK1"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "DARKK")

users = {ADMIN_USER}
sessions = {}
notifications = {}
lock = threading.Lock()

PAGE = r'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DARK BREACH</title>
<style>
*{box-sizing:border-box}
body{
 margin:0;background:#050505;color:white;
 font-family:Arial,sans-serif;text-align:center;
 min-height:100vh;overflow-x:hidden
}
body:before{
 content:"";position:fixed;inset:0;pointer-events:none;
 background:radial-gradient(circle at center,#28000055,transparent 65%);
 z-index:-1
}
h1{color:#ff2020;letter-spacing:5px;text-shadow:0 0 20px red}
.panel{
 width:min(420px,92%);margin:70px auto;padding:30px;
 background:#101010;border:1px solid #650000;
 border-radius:15px;box-shadow:0 0 30px #50000055
}
input,button{
 width:100%;padding:14px;margin:9px 0;
 border-radius:8px;border:1px solid #5c1717;
 background:#080808;color:white;font-size:16px
}
button{
 background:#a00000;border:0;font-weight:bold;
 cursor:pointer;transition:.2s
}
button:hover{background:#ed1010;box-shadow:0 0 20px red}
.hidden{display:none}
.red{color:#ff2424}
.small{color:#999;font-size:12px}
#loading{margin:50px auto;width:min(450px,90%)}
.bar{height:13px;background:#222;border-radius:20px;overflow:hidden}
#progress{height:100%;width:0;background:red;box-shadow:0 0 15px red}
#percent{font-size:35px;color:red;margin:20px}
#hacked{margin:80px auto;width:min(500px,92%)}
#hacked h1{font-size:40px;animation:flash 1s infinite alternate}
@keyframes flash{from{text-shadow:0 0 5px red}to{text-shadow:0 0 35px red}}
.member{padding:12px;border-bottom:1px solid #333;text-align:right}
#notice{color:#ff5555;margin:12px}
</style>
</head>
<body>

<section id="login" class="panel">
<h1>DARK BREACH</h1>
<p class="red">SECURE ACCESS SYSTEM</p>
<input id="username" placeholder="اسم المستخدم">
<input id="age" type="number" min="1" max="99" placeholder="كم عمرك؟">
<div id="adminArea" class="hidden">
<input id="adminCode" type="password" placeholder="رمز الإدارة">
</div>
<button onclick="login()">دخول النظام</button>
<p id="loginError" class="red"></p>
<p class="small">العمر اختياري للاستخدام داخل المحاكاة فقط.</p>
</section>

<section id="home" class="panel hidden">
<h1>DARK BREACH</h1>
<p id="welcome"></p>
<button onclick="startExperience()">اضغط للبدء</button>
<div id="notice"></div>

<div id="adminPanel" class="hidden">
<hr>
<h2 class="red">لوحة الإدارة</h2>
<input id="newUser" placeholder="اسم العضو الجديد">
<button onclick="addUser()">إضافة عضو</button>
<input id="targetUser" placeholder="اسم العضو">
<input id="noticeText" placeholder="نص الإشعار">
<button onclick="sendNotice()">إرسال إشعار</button>
<h3>الأعضاء</h3>
<div id="members"></div>
</div>
<button onclick="logout()">تسجيل خروج</button>
</section>

<section id="loading" class="hidden">
<h1>DARK BREACH</h1>
<p id="status">جاري تهيئة التجربة...</p>
<div id="percent">0%</div>
<div class="bar"><div id="progress"></div></div>
</section>

<section id="hacked" class="hidden">
<h1>تم تهكيرك!</h1>
<h2 class="red">تم جمع معلوماتك!</h2>
<p id="collected"></p>
<p class="small">هذه محاكاة تمثيلية. لم يتم اختراق جهازك أو جمع بياناتك سراً.</p>
<button onclick="backHome()">العودة</button>
</section>

<script>
let token="";
let myName="";
let myAge="";
let isAdmin=false;
let timer=null;

document.getElementById("username").addEventListener("input",()=>{
 const show=document.getElementById("username").value.trim()==="DARK1";
 document.getElementById("adminArea").classList.toggle("hidden",!show);
});

async function api(path,data={}){
 const r=await fetch(path,{
  method:"POST",
  headers:{"Content-Type":"application/json","X-Session":token},
  body:JSON.stringify(data)
 });
 return await r.json();
}

async function login(){
 const username=document.getElementById("username").value.trim();
 const age=document.getElementById("age").value;
 const password=document.getElementById("adminCode").value;

 if(!username||!age){
  document.getElementById("loginError").textContent="أدخل اسمك وعمرك أولاً";
  return;
 }

 const result=await api("/api/login",{username,age,password});
 if(!result.ok){
  document.getElementById("loginError").textContent=result.error||"تعذر الدخول";
  return;
 }

 token=result.token;
 myName=username;
 myAge=age;
 isAdmin=result.admin;

 document.getElementById("login").classList.add("hidden");
 document.getElementById("home").classList.remove("hidden");
 document.getElementById("welcome").textContent="أهلاً بك في DARK BREACH: "+myName;
 document.getElementById("adminPanel").classList.toggle("hidden",!isAdmin);

 ping();
 if(isAdmin)loadMembers();
}

async function ping(){
 if(!token)return;
 const r=await api("/api/ping");
 if(r.notices&&r.notices.length){
  document.getElementById("notice").textContent=r.notices.join(" | ");
 }
 setTimeout(ping,5000);
}

async function loadMembers(){
 if(!isAdmin)return;
 const r=await api("/api/members");
 if(r.ok){
  document.getElementById("members").innerHTML="";
  r.members.forEach(m=>{
   const div=document.createElement("div");
   div.className="member";
   div.textContent=m.name+" — "+(m.online?"متصل":"غير متصل");
   const b=document.createElement("button");
   b.textContent="حذف العضو";
   b.onclick=()=>removeUser(m.name);
   div.appendChild(b);
   document.getElementById("members").appendChild(div);
  });
 }
 setTimeout(loadMembers,5000);
}

async function addUser(){
 const name=document.getElementById("newUser").value.trim();
 if(!name)return;
 const r=await api("/api/add",{name});
 alert(r.ok?"تمت إضافة العضو":"تعذر إضافة العضو");
 document.getElementById("newUser").value="";
}

async function removeUser(name){
 if(!confirm("حذف العضو "+name+"؟"))return;
 const r=await api("/api/remove",{name});
 if(r.ok)loadMembers();
}

async function sendNotice(){
 const name=document.getElementById("targetUser").value.trim();
 const message=document.getElementById("noticeText").value.trim();
 if(!name||!message)return;
 const r=await api("/api/notify",{name,message});
 alert(r.ok?"تم إرسال الإشعار":"تعذر الإرسال");
}

function startExperience(){
 document.getElementById("home").classList.add("hidden");
 document.getElementById("loading").classList.remove("hidden");
 let p=0;
 const statuses=[
  "جاري تهيئة النظام...",
  "جاري فحص المحاكاة...",
  "جاري تجهيز الشاشة...",
  "اكتملت العملية..."
 ];
 timer=setInterval(()=>{
  p+=2;
  document.getElementById("progress").style.width=p+"%";
  document.getElementById("percent").textContent=p+"%";
  document.getElementById("status").textContent=statuses[Math.min(3,Math.floor(p/26))];
  if(p>=100){
   clearInterval(timer);
   document.getElementById("loading").classList.add("hidden");
   document.getElementById("hacked").classList.remove("hidden");
   document.getElementById("collected").textContent="الاسم: "+myName+" | العمر: "+myAge;
  }
 },90);
}

function backHome(){
 document.getElementById("hacked").classList.add("hidden");
 document.getElementById("home").classList.remove("hidden");
}

async function logout(){
 if(token)await api("/api/logout");
 token="";
 location.reload();
}
</script>
</body>
</html>
'''

def reply(handler, data, status=200):
    raw = json.dumps(data, ensure_ascii=False).encode()
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(raw)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(raw)

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        raw = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def read_data(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 10000:
                return {}
            return json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return {}

    def session(self):
        token = self.headers.get("X-Session", "")
        with lock:
            return sessions.get(token)

    def do_POST(self):
        data = self.read_data()
        path = self.path

        if path == "/api/login":
            name = str(data.get("username", "")).strip()
            age = str(data.get("age", "")).strip()
            password = str(data.get("password", ""))

            if not name or not age.isdigit() or not 1 <= int(age) <= 99:
                reply(self, {"ok": False, "error": "الاسم أو العمر غير صحيح"})
                return

            if name == ADMIN_USER:
                if not secrets.compare_digest(password, ADMIN_PASSWORD):
                    reply(self, {"ok": False, "error": "رمز الإدارة غير صحيح"})
                    return
                admin = True
            else:
                with lock:
                    if name not in users:
                        reply(self, {"ok": False, "error": "هذا الاسم غير مسجل"})
                        return
                admin = False

            token = secrets.token_urlsafe(32)
            with lock:
                sessions[token] = {
                    "name": name,
                    "age": age,
                    "admin": admin,
                    "last": time.time()
                }
            reply(self, {"ok": True, "token": token, "admin": admin})
            return

        s = self.session()
        if not s:
            reply(self, {"ok": False, "error": "انتهت الجلسة"})
            return

        if path == "/api/ping":
            with lock:
                s["last"] = time.time()
                notices = notifications.pop(s["name"], [])
            reply(self, {"ok": True, "notices": notices})
            return

        if path == "/api/logout":
            token = self.headers.get("X-Session", "")
            with lock:
                sessions.pop(token, None)
            reply(self, {"ok": True})
            return

        if not s["admin"]:
            reply(self, {"ok": False, "error": "غير مصرح"})
            return

        if path == "/api/members":
            with lock:
                now = time.time()
                result = [
                    {"name": name, "online": any(
                        x["name"] == name and now - x["last"] < 18
                        for x in sessions.values()
                    )}
                    for name in users
                ]
            reply(self, {"ok": True, "members": result})
            return

        if path == "/api/add":
            name = str(data.get("name", "")).strip()
            if not name or len(name) > 30 or name == ADMIN_USER:
                reply(self, {"ok": False})
                return
            with lock:
                users.add(name)
            reply(self, {"ok": True})
            return

        if path == "/api/remove":
            name = str(data.get("name", "")).strip()
            if name == ADMIN_USER:
                reply(self, {"ok": False})
                return
            with lock:
                users.discard(name)
                for token, item in list(sessions.items()):
                    if item["name"] == name:
                        del sessions[token]
            reply(self, {"ok": True})
            return

        if path == "/api/notify":
            name = str(data.get("name", "")).strip()
            message = str(data.get("message", "")).strip()
            with lock:
                if name not in users or not message:
                    reply(self, {"ok": False})
                    return
                notifications.setdefault(name, []).append(message[:200])
            reply(self, {"ok": True})
            return

        reply(self, {"ok": False}, 404)

server = ThreadingHTTPServer((HOST, PORT), Handler)
print("DARK BREACH running on port", PORT)
server.serve_forever()
