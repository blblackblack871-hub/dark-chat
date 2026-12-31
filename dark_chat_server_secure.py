
import os
import json
import time
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8000"))

ADMIN_USER = "DARK1"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "DARKK")

users = {ADMIN_USER}
sessions = {}
notifications = {}
messages = []
points = {}
lock = threading.Lock()

PAGE = r'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DARK BREACH</title>
<style>
*{box-sizing:border-box}
:root{--red:#ff1717;--dark:#080808;--panel:#111}
body{
 margin:0;background:#050505;color:white;font-family:Arial,sans-serif;
 min-height:100vh;overflow-x:hidden
}
body:before{
 content:"";position:fixed;inset:0;z-index:-2;
 background:
 radial-gradient(ellipse at 50% 0%,#50000055,transparent 55%),
 radial-gradient(ellipse at 100% 100%,#26000044,transparent 50%);
}
body:after{
 content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;
 opacity:.13;
 background-image:linear-gradient(#ff2020 1px,transparent 1px),
 linear-gradient(90deg,#ff2020 1px,transparent 1px);
 background-size:45px 45px;
 mask-image:linear-gradient(transparent,black,transparent);
}
*{scrollbar-color:#740000 #080808}
header{
 position:sticky;top:0;z-index:5;background:#080808ee;
 border-bottom:1px solid #6c0000;padding:15px;
 display:flex;justify-content:space-between;align-items:center;
 box-shadow:0 5px 25px #50000033
}
.logo{font-size:22px;font-weight:bold;color:var(--red);letter-spacing:3px}
.status{font-size:11px;color:#aaa}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;
 background:#ff2222;box-shadow:0 0 10px red;margin-left:6px}
.container{width:min(1100px,94%);margin:25px auto}
.panel{
 background:linear-gradient(145deg,#151515,#090909);
 border:1px solid #4c1010;border-radius:13px;
 padding:20px;margin-bottom:17px;
 box-shadow:0 0 25px #3b000022
}
.login{width:min(420px,92%);margin:85px auto;text-align:center}
h1,h2,h3{color:#ff2929}
h1{letter-spacing:4px;text-shadow:0 0 20px #a00000}
input,textarea,select{
 width:100%;padding:13px;margin:7px 0;
 color:white;background:#080808;border:1px solid #4d1717;
 border-radius:7px;outline:none;font-size:15px
}
input:focus,textarea:focus{border-color:red;box-shadow:0 0 12px #850000}
button{
 background:linear-gradient(100deg,#650000,#c00000);
 border:1px solid #b51a1a;color:white;border-radius:7px;
 padding:12px 16px;margin:5px;cursor:pointer;font-weight:bold;
 transition:.2s
}
button:hover{filter:brightness(1.5);box-shadow:0 0 18px #b00000}
button:active{transform:scale(.97)}
.full{width:100%;margin:7px 0}
.hidden{display:none!important}
.muted{color:#888;font-size:12px}
.red{color:#ff2929}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:15px}
@media(max-width:650px){.grid{grid-template-columns:1fr}}
.statrow{display:flex;gap:10px;flex-wrap:wrap}
.stat{
 flex:1;min-width:100px;padding:15px;background:#090909;
 border:1px solid #4b1111;border-radius:9px;text-align:center
}
.stat strong{display:block;color:#ff3030;font-size:24px;margin-bottom:5px}
.tabs{display:flex;gap:5px;overflow:auto;margin-bottom:15px}
.tabs button{white-space:nowrap}
.member,.chatmsg{
 padding:12px;margin:7px 0;background:#090909;
 border:1px solid #321010;border-radius:8px
}
.member{display:flex;justify-content:space-between;align-items:center;gap:8px}
.online{color:#32df7c}.offline{color:#777}
.chatbox{
 height:290px;overflow-y:auto;background:#070707;
 border:1px solid #351010;border-radius:8px;padding:10px
}
.chatmsg b{color:#ff4545}
.chatmsg small{color:#777;display:block;margin-top:5px}
.bar{height:12px;background:#242424;border-radius:20px;overflow:hidden}
#progress{height:100%;width:0;background:linear-gradient(90deg,#700000,red);
 box-shadow:0 0 15px red}
#loading{text-align:center;margin:100px auto;width:min(450px,90%)}
#percent{font-size:42px;color:red;margin:20px}
#hacked{text-align:center;margin:80px auto;width:min(550px,92%)}
#hacked h1{font-size:42px;animation:glitch .3s infinite alternate}
@keyframes glitch{
 0%{transform:translate(0);text-shadow:2px 0 red}
 100%{transform:translate(1px,-1px);text-shadow:-3px 0 #ff7777,0 0 25px red}
}
.scan{height:2px;background:red;box-shadow:0 0 15px red;animation:scan 2s infinite}
@keyframes scan{0%{transform:translateX(100%)}100%{transform:translateX(-100%)}}
.badge{
 display:inline-block;padding:5px 9px;border:1px solid #7b1717;
 border-radius:20px;color:#ff5555;font-size:11px;margin:3px
}
.notice{padding:12px;color:#ff6666;background:#220000;border-radius:7px}
.footer{text-align:center;color:#555;font-size:11px;padding:20px}
</style>
</head>
<body>

<header>
 <div class="logo">DARK BREACH</div>
 <div class="status"><span class="dot"></span>SYSTEM ONLINE</div>
</header>

<section id="login" class="panel login">
 <h1>DARK BREACH</h1>
 <p class="muted">BLACKOUT EDITION // ACCESS TERMINAL</p>
 <div class="scan"></div>
 <input id="username" placeholder="اسم المستخدم" maxlength="30">
 <input id="age" type="number" min="1" max="99" placeholder="كم عمرك؟">
 <div id="adminArea" class="hidden">
  <input id="adminCode" type="password" placeholder="رمز الإدارة">
 </div>
 <button class="full" onclick="login()">دخول النظام</button>
 <p id="loginError" class="red"></p>
 <p class="muted">تجربة ترفيهية فقط — لا يوجد اختراق حقيقي.</p>
</section>

<section id="home" class="container hidden">
 <div class="panel">
  <h2 id="welcome">مرحباً</h2>
  <span id="roleBadge" class="badge">MEMBER</span>
  <div class="statrow">
   <div class="stat"><strong id="onlineCount">0</strong>متصل الآن</div>
   <div class="stat"><strong id="myPoints">0</strong>نقاطك</div>
   <div class="stat"><strong id="myRank">#-</strong>ترتيبك</div>
  </div>
 </div>

 <div class="tabs">
  <button onclick="showTab('dashboard')">الرئيسية</button>
  <button onclick="showTab('chat')">الشات</button>
  <button onclick="showTab('membersTab')">الأعضاء</button>
  <button onclick="showTab('achievements')">الإنجازات</button>
  <button id="adminTabButton" class="hidden" onclick="showTab('adminTab')">الإدارة</button>
 </div>

 <section id="dashboard" class="panel tab">
  <h2>COMMAND CENTER</h2>
  <p class="muted">مرحباً بك في مركز عمليات DARK.</p>
  <button class="full" onclick="startExperience()">⚡ تشغيل التجربة السينمائية</button>
  <div id="noticeArea"></div>
  <h3>لوحة المتصدرين</h3>
  <div id="leaderboard"></div>
 </section>

 <section id="chat" class="panel tab hidden">
  <h2>GLOBAL CHAT</h2>
  <div class="chatbox" id="chatbox"></div>
  <input id="chatInput" placeholder="اكتب رسالتك..." maxlength="300"
   onkeydown="if(event.key==='Enter')sendMessage()">
  <button class="full" onclick="sendMessage()">إرسال الرسالة</button>
  <p class="muted">احترم الأعضاء ولا تشارك معلوماتك الشخصية.</p>
 </section>

 <section id="membersTab" class="panel tab hidden">
  <h2>MEMBER NETWORK</h2>
  <div id="memberList"></div>
 </section>

 <section id="achievements" class="panel tab hidden">
  <h2>ACHIEVEMENTS</h2>
  <div id="achievementList"></div>
 </section>

 <section id="adminTab" class="panel tab hidden">
  <h2>ADMIN CONTROL</h2>
  <h3>إضافة عضو</h3>
  <input id="newUser" placeholder="اسم العضو الجديد" maxlength="30">
  <button class="full" onclick="addUser()">إضافة عضو</button>
  <h3>إرسال إشعار</h3>
  <input id="targetUser" placeholder="اسم العضو">
  <input id="noticeText" placeholder="نص الإشعار" maxlength="200">
  <button class="full" onclick="sendNotice()">إرسال الإشعار</button>
  <h3>إدارة الأعضاء</h3>
  <div id="adminMembers"></div>
 </section>

 <button class="full" onclick="logout()">تسجيل خروج</button>
</section>

<section id="loading" class="hidden">
 <h1>DARK BREACH</h1>
 <p id="status">جاري تهيئة النظام...</p>
 <div id="percent">0%</div>
 <div class="bar"><div id="progress"></div></div>
 <p class="muted">BLACKOUT PROTOCOL</p>
</section>

<section id="hacked" class="hidden">
 <h1>تم تهكيرك!</h1>
 <h2>ACCESS SIMULATION COMPLETE</h2>
 <div class="scan"></div>
 <p id="collected"></p>
 <p class="muted">هذه محاكاة تمثيلية. لم يتم اختراق جهازك أو سرقة بياناتك.</p>
 <button onclick="backHome()">العودة للنظام</button>
</section>

<div class="footer">DARK BREACH // BLACKOUT EDITION</div>

<script>
let token="";
let myName="";
let myAge="";
let isAdmin=false;
let lastChatCount=0;
let currentTab="dashboard";
let audioContext=null;
let pollTimer=null;

const $=id=>document.getElementById(id);

$("username").addEventListener("input",()=>{
 $("adminArea").classList.toggle("hidden",$("username").value.trim()!=="DARK1");
});

function sound(freq=600,duration=.12){
 try{
  audioContext=audioContext||new(window.AudioContext||window.webkitAudioContext)();
  const osc=audioContext.createOscillator();
  const gain=audioContext.createGain();
  osc.connect(gain);gain.connect(audioContext.destination);
  osc.frequency.value=freq;osc.type="sine";
  gain.gain.setValueAtTime(.06,audioContext.currentTime);
  gain.gain.exponentialRampToValueAtTime(.001,audioContext.currentTime+duration);
  osc.start();osc.stop(audioContext.currentTime+duration);
 }catch(e){}
}

async function api(path,data={}){
 const r=await fetch(path,{
  method:"POST",
  headers:{"Content-Type":"application/json","X-Session":token},
  body:JSON.stringify(data)
 });
 return await r.json();
}

async function login(){
 const username=$("username").value.trim();
 const age=$("age").value;
 const password=$("adminCode").value;
 if(!username||!age){
  $("loginError").textContent="أدخل اسم المستخدم والعمر";
  return;
 }
 const r=await api("/api/login",{username,age,password});
 if(!r.ok){$("loginError").textContent=r.error||"فشل الدخول";return}
 token=r.token;myName=username;myAge=age;isAdmin=r.admin;
 $("login").classList.add("hidden");
 $("home").classList.remove("hidden");
 $("welcome").textContent="مرحباً "+myName;
 $("roleBadge").textContent=isAdmin?"OWNER":"MEMBER";
 $("adminTabButton").classList.toggle("hidden",!isAdmin);
 sound(800);
 refresh();
 poll();
}

function showTab(id){
 currentTab=id;
 document.querySelectorAll(".tab").forEach(x=>x.classList.add("hidden"));
 $(id).classList.remove("hidden");
 sound(450);
 if(id==="chat")loadChat();
 if(id==="membersTab")loadMembers();
 if(id==="achievements")loadAchievements();
 if(id==="adminTab"&&isAdmin)loadAdminMembers();
}

async function refresh(){
 const r=await api("/api/ping");
 if(!r.ok)return;
 $("onlineCount").textContent=r.online;
 $("myPoints").textContent=r.points;
 $("myRank").textContent=r.rank;
 $("noticeArea").innerHTML="";
 (r.notices||[]).forEach(n=>{
  const d=document.createElement("div");d.className="notice";d.textContent="🔔 "+n;
  $("noticeArea").appendChild(d);sound(900);
 });
 $("leaderboard").innerHTML="";
 (r.leaderboard||[]).forEach((m,i)=>{
  const d=document.createElement("div");d.className="member";
  d.textContent=(i+1)+". "+m.name+" — "+m.points+" نقطة";
  $("leaderboard").appendChild(d);
 });
}

async function poll(){
 if(!token)return;
 await refresh();
 if(currentTab==="chat")await loadChat();
 if(currentTab==="membersTab")await loadMembers();
 if(currentTab==="adminTab"&&isAdmin)await loadAdminMembers();
 pollTimer=setTimeout(poll,4000);
}

async function loadChat(){
 const r=await api("/api/chat");
 if(!r.ok)return;
 if(r.messages.length!==lastChatCount){
  $("chatbox").innerHTML="";
  r.messages.forEach(m=>{
   const d=document.createElement("div");d.className="chatmsg";
   const b=document.createElement("b");b.textContent=m.name;
   const t=document.createElement("div");t.textContent=m.text;
   const s=document.createElement("small");s.textContent=m.time;
   d.append(b,t,s);$("chatbox").appendChild(d);
  });
  $("chatbox").scrollTop=$("chatbox").scrollHeight;
  if(lastChatCount&&r.messages.length>lastChatCount)sound(700);
  lastChatCount=r.messages.length;
 }
}

async function sendMessage(){
 const text=$("chatInput").value.trim();
 if(!text)return;
 const r=await api("/api/chat_send",{text});
 if(r.ok){$("chatInput").value="";await loadChat();sound(650)}
}

async function loadMembers(){
 const r=await api("/api/members");
 if(!r.ok)return;
 $("memberList").innerHTML="";
 r.members.forEach(m=>{
  const d=document.createElement("div");d.className="member";
  const left=document.createElement("span");left.textContent=m.name;
  const right=document.createElement("span");
  right.className=m.online?"online":"offline";
  right.textContent=m.online?"● Online":"● Offline";
  d.append(left,right);$("memberList").appendChild(d);
 });
}

async function loadAdminMembers(){
 const r=await api("/api/members");
 if(!r.ok)return;
 $("adminMembers").innerHTML="";
 r.members.forEach(m=>{
  const d=document.createElement("div");d.className="member";
  const t=document.createElement("span");
  t.textContent=m.name+" — "+(m.online?"متصل":"غير متصل");
  d.appendChild(t);
  if(m.name!=="DARK1"){
   const b=document.createElement("button");b.textContent="حذف";
   b.onclick=()=>removeUser(m.name);d.appendChild(b);
  }
  $("adminMembers").appendChild(d);
 });
}

async function addUser(){
 const name=$("newUser").value.trim();
 if(!name)return;
 const r=await api("/api/add",{name});
 alert(r.ok?"تمت إضافة العضو":"تعذر إضافة العضو");
 $("newUser").value="";
 loadAdminMembers();
}

async function removeUser(name){
 if(!confirm("هل تريد حذف "+name+"؟"))return;
 const r=await api("/api/remove",{name});
 if(r.ok)loadAdminMembers();
}

async function sendNotice(){
 const name=$("targetUser").value.trim();
 const message=$("noticeText").value.trim();
 if(!name||!message)return;
 const r=await api("/api/notify",{name,message});
 alert(r.ok?"تم إرسال الإشعار":"تعذر الإرسال");
}

function loadAchievements(){
 const r=[
  ["FIRST ACCESS","أول دخول للنظام",true],
  ["CHAT MEMBER","شارك في الشات",lastChatCount>0],
  ["ACTIVE USER","نشاط داخل الموقع",true],
  ["BLACKOUT","شاهد التجربة السينمائية",true]
 ];
 $("achievementList").innerHTML="";
 r.forEach(a=>{
  const d=document.createElement("div");d.className="member";
  d.textContent=(a[2]?"🏆 ":"🔒 ")+a[0]+" — "+a[1];
  $("achievementList").appendChild(d);
 });
}

function startExperience(){
 $("home").classList.add("hidden");
 $("loading").classList.remove("hidden");
 sound(180,.4);
 let p=0;
 const statuses=[
  "تهيئة النظام...",
  "فحص واجهة المحاكاة...",
  "تحميل البروتوكولات...",
  "تجهيز العرض النهائي..."
 ];
 const timer=setInterval(()=>{
  p+=2;
  $("progress").style.width=p+"%";
  $("percent").textContent=p+"%";
  $("status").textContent=statuses[Math.min(3,Math.floor(p/26))];
  if(p>=100){
   clearInterval(timer);
   $("loading").classList.add("hidden");
   $("hacked").classList.remove("hidden");
   $("collected").textContent="الاسم: "+myName+" | العمر: "+myAge;
   sound(1000,.3);
  }
 },70);
}

function backHome(){
 $("hacked").classList.add("hidden");
 $("home").classList.remove("hidden");
}

async function logout(){
 if(token)await api("/api/logout");
 token="";
 if(pollTimer)clearTimeout(pollTimer);
 location.reload();
}
</script>
</body>
</html>
'''

def send_json(h, data, status=200):
    raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
    h.send_response(status)
    h.send_header("Content-Type", "application/json; charset=utf-8")
    h.send_header("Content-Length", str(len(raw)))
    h.send_header("Cache-Control", "no-store")
    h.end_headers()
    h.wfile.write(raw)

def get_user(h):
    token = h.headers.get("X-Session", "")
    with lock:
        s = sessions.get(token)
        if s:
            s["last"] = time.time()
        return s

def online_count():
    now = time.time()
    return sum(1 for s in sessions.values() if now-s["last"] < 18)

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

    def do_POST(self):
        data = self.read_data()
        path = self.path

        if path == "/api/login":
            name = str(data.get("username", "")).strip()
            age = str(data.get("age", "")).strip()
            password = str(data.get("password", ""))

            if not name or len(name) > 30 or not age.isdigit() or not 1 <= int(age) <= 99:
                send_json(self, {"ok": False, "error": "الاسم أو العمر غير صحيح"})
                return

            if name == ADMIN_USER:
                if not secrets.compare_digest(password, ADMIN_PASSWORD):
                    send_json(self, {"ok": False, "error": "رمز الإدارة غير صحيح"})
                    return
                admin = True
            else:
                with lock:
                    if name not in users:
                        send_json(self, {"ok": False, "error": "هذا الاسم غير مسجل من الإدارة"})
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
                points.setdefault(name, 0)

            send_json(self, {"ok": True, "token": token, "admin": admin})
            return

        s = get_user(self)
        if not s:
            send_json(self, {"ok": False, "error": "انتهت الجلسة"})
            return

        name = s["name"]

        if path == "/api/ping":
            with lock:
                notices = notifications.pop(name, [])
                ranking = sorted(points.items(), key=lambda x: x[1], reverse=True)
                rank = next((i+1 for i, item in enumerate(ranking) if item[0] == name), 0)
                result = {
                    "ok": True,
                    "notices": notices,
                    "online": online_count(),
                    "points": points.get(name, 0),
                    "rank": "#" + str(rank) if rank else "#-",
                    "leaderboard": [
                        {"name": n, "points": p} for n, p in ranking[:10]
                    ]
                }
            send_json(self, result)
            return

        if path == "/api/logout":
            token = self.headers.get("X-Session", "")
            with lock:
                sessions.pop(token, None)
            send_json(self, {"ok": True})
            return

        if path == "/api/chat":
            with lock:
                result = list(messages[-60:])
            send_json(self, {"ok": True, "messages": result})
            return

        if path == "/api/chat_send":
            text = str(data.get("text", "")).strip()
            if not text:
                send_json(self, {"ok": False})
                return
            text = text[:300]
            with lock:
                messages.append({
                    "name": name,
                    "text": text,
                    "time": time.strftime("%H:%M:%S")
                })
                points[name] = points.get(name, 0) + 1
                if len(messages) > 150:
                    del messages[:-150]
            send_json(self, {"ok": True})
            return

        if path == "/api/members":
            with lock:
                now = time.time()
                result = [
                    {
                        "name": n,
                        "online": any(
                            x["name"] == n and now-x["last"] < 18
                            for x in sessions.values()
                        )
                    } for n in sorted(users)
                ]
            send_json(self, {"ok": True, "members": result})
            return

        if not s["admin"]:
            send_json(self, {"ok": False, "error": "غير مصرح"})
            return

        if path == "/api/add":
            new_name = str(data.get("name", "")).strip()
            if not new_name or len(new_name) > 30 or new_name == ADMIN_USER:
                send_json(self, {"ok": False})
                return
            with lock:
                users.add(new_name)
                points.setdefault(new_name, 0)
            send_json(self, {"ok": True})
            return

        if path == "/api/remove":
            target = str(data.get("name", "")).strip()
            if target == ADMIN_USER:
                send_json(self, {"ok": False})
                return
            with lock:
                users.discard(target)
                for tok, item in list(sessions.items()):
                    if item["name"] == target:
                        del sessions[tok]
                notifications.pop(target, None)
            send_json(self, {"ok": True})
            return

        if path == "/api/notify":
            target = str(data.get("name", "")).strip()
            message = str(data.get("message", "")).strip()[:200]
            with lock:
                if target not in users or not message:
                    send_json(self, {"ok": False})
                    return
                notifications.setdefault(target, []).append(message)
            send_json(self, {"ok": True})
            return

        send_json(self, {"ok": False}, 404)

server = ThreadingHTTPServer((HOST, PORT), Handler)
print("DARK BREACH BLACKOUT running on port", PORT)
server.serve_forever()
