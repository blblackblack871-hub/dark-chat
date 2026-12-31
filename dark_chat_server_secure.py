
import os, json, base64, hmac, secrets, threading, time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8000"))
DARK_PASSWORD = os.environ.get("DARK_PASSWORD", "")
SHANX_PASSWORD = os.environ.get("SHANX_PASSWORD", "")

if not DARK_PASSWORD or not SHANX_PASSWORD:
    raise RuntimeError("Set passwords in environment variables")

messages, sessions = [], {}
lock = threading.Lock()
next_id = 1
announcement = ""
maintenance = False

PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DARK ELITE</title>
<style>
*{box-sizing:border-box}
:root{--purple:#a855f7;--light:#e9c7ff;--bg:#08050e}
body{
 margin:0;min-height:100vh;color:white;font-family:Tahoma,Arial;
 background:radial-gradient(ellipse at 50% -15%,#542078 0%,#170d24 42%,#07050b 100%);
 overflow-x:hidden
}
body:before{
 content:"";position:fixed;inset:-50%;pointer-events:none;z-index:-1;
 background:conic-gradient(from 0deg,transparent,#a855f710,transparent,#7e22ce16,transparent);
 animation:ambient 22s linear infinite
}
body:after{
 content:"";position:fixed;inset:0;pointer-events:none;z-index:0;opacity:.15;
 background-image:radial-gradient(#d8b4fe 1px,transparent 1px);
 background-size:35px 35px;
 mask-image:linear-gradient(to bottom,black,transparent 90%)
}
#particles{position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:0}
.particle{
 position:absolute;width:3px;height:3px;border-radius:50%;
 background:#d8a5ff;box-shadow:0 0 12px #c084fc;
 animation:floatUp linear infinite;opacity:0
}
@keyframes floatUp{
 0%{transform:translateY(30px) scale(.5);opacity:0}
 15%{opacity:.8}85%{opacity:.5}
 100%{transform:translateY(-110vh) scale(1.5);opacity:0}
}
@keyframes ambient{to{transform:rotate(360deg)}}
@keyframes glow{
 0%,100%{text-shadow:0 0 8px #a855f7,0 0 20px #9333ea}
 50%{text-shadow:0 0 18px #e9c7ff,0 0 45px #a855f7,0 0 70px #7e22ce}
}
@keyframes enter{
 from{opacity:0;transform:translateY(28px) scale(.97);filter:blur(5px)}
 to{opacity:1;transform:translateY(0) scale(1);filter:blur(0)}
}
@keyframes slideRight{
 from{opacity:0;transform:translateX(35px)}
 to{opacity:1;transform:translateX(0)}
}
@keyframes slideLeft{
 from{opacity:0;transform:translateX(-35px)}
 to{opacity:1;transform:translateX(0)}
}
@keyframes pulse{
 0%,100%{box-shadow:0 0 8px #a855f733}
 50%{box-shadow:0 0 25px #a855f777,0 0 45px #7e22ce33}
}
@keyframes borderGlow{
 0%,100%{border-color:#a855f755}
 50%{border-color:#d8a5ff}
}
@keyframes scan{
 0%{transform:translateY(-120%)}
 100%{transform:translateY(400%)}
}
@keyframes onlinePulse{
 0%,100%{box-shadow:0 0 0 0 #4ade8055}
 50%{box-shadow:0 0 0 7px #4ade8000}
}
@keyframes logoFloat{
 0%,100%{transform:translateY(0)}
 50%{transform:translateY(-5px)}
}
@keyframes reveal{
 from{opacity:0;clip-path:inset(0 50% 0 50%)}
 to{opacity:1;clip-path:inset(0 0 0 0)}
}
header{
 position:sticky;top:0;z-index:10;padding:17px 5%;
 display:flex;justify-content:space-between;align-items:center;
 background:#0b0814dd;backdrop-filter:blur(18px);
 border-bottom:1px solid #a855f755;animation:borderGlow 4s infinite
}
.logo{
 font-size:27px;font-weight:900;letter-spacing:6px;
 color:var(--light);animation:glow 3s infinite,logoFloat 4s ease-in-out infinite
}
header span{font-size:11px;color:#bda6d3;letter-spacing:2px}
main{position:relative;z-index:1;max-width:1150px;margin:35px auto;padding:15px}
.panel{
 position:relative;overflow:hidden;
 background:linear-gradient(145deg,#21152fef,#100b19f5);
 border:1px solid #a855f755;border-radius:20px;padding:22px;
 box-shadow:0 15px 60px #0009,0 0 25px #9333ea12;
 backdrop-filter:blur(14px);
 animation:enter .7s both
}
.panel:before{
 content:"";position:absolute;top:0;left:0;width:100%;height:2px;
 background:linear-gradient(90deg,transparent,#e9c7ff,transparent);
 opacity:.65;animation:scan 7s linear infinite;pointer-events:none
}
h1{color:#d8a5ff;text-align:center;letter-spacing:3px}
h2{letter-spacing:2px}
.hint{text-align:center;color:#a99bb8;font-size:12px;line-height:1.8}
input{
 width:100%;padding:14px;margin:8px 0;background:#0b0912;
 border:1px solid #56346c;border-radius:10px;color:white;outline:none;
 transition:.3s;font-family:inherit
}
input:focus{
 border-color:#c084fc;box-shadow:0 0 0 3px #9333ea22,0 0 22px #9333ea55;
 transform:translateY(-2px)
}
button{
 position:relative;overflow:hidden;padding:12px 17px;
 border:1px solid #c084fc66;border-radius:10px;
 background:linear-gradient(110deg,#6822a0,#a855f7);
 color:white;font-weight:bold;cursor:pointer;transition:.25s;
 font-family:inherit
}
button:before{
 content:"";position:absolute;top:-50%;left:-100%;width:50%;height:200%;
 background:linear-gradient(90deg,transparent,#ffffff55,transparent);
 transform:skewX(-25deg);transition:.5s
}
button:hover:before{left:150%}
button:hover{
 transform:translateY(-3px) scale(1.025);
 box-shadow:0 7px 25px #a855f777,0 0 12px #d8a5ff44
}
button:active{transform:scale(.96)}
.wide{width:100%;margin-top:12px}
.hidden{display:none!important}
#notice{color:#ff9999;text-align:center;min-height:24px}
#login{
 max-width:440px;margin:65px auto;padding:35px;
 animation:enter .9s both, pulse 5s infinite
}
#login .logo{animation:glow 2s infinite,logoFloat 3s infinite}
#login button{animation:pulse 3s infinite}
.layout{display:grid;grid-template-columns:245px 1fr;gap:17px}
.members{animation:slideRight .8s both}
.members h3{color:#d8a5ff}
.member{
 display:flex;align-items:center;gap:12px;padding:13px;margin:10px 0;
 background:#0e0b17;border:1px solid #ffffff12;border-radius:12px;
 transition:.3s;animation:slideRight .7s both
}
.member:nth-child(2){animation-delay:.15s}
.member:nth-child(3){animation-delay:.3s}
.member:hover{
 transform:translateX(-5px);border-color:#a855f7;
 box-shadow:0 0 18px #9333ea33
}
.avatar,.profile-avatar{
 width:43px;height:43px;border-radius:13px;display:grid;place-items:center;
 font-weight:bold;background:linear-gradient(140deg,#6822a0,#c084fc);
 box-shadow:0 0 15px #9333ea66;animation:glow 4s infinite
}
.member-info{flex:1}.member-info b{display:block;font-size:13px}
.status{font-size:10px;color:#aaa;margin-top:5px}
.green{color:#4ade80;animation:onlinePulse 2s infinite}
.offline{color:#777}
.chat-title{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
.chat-title h1{animation:glow 4s infinite}
#messages{
 height:390px;overflow-y:auto;background:#0b0912;
 border:1px solid #ffffff12;border-radius:14px;padding:13px;margin:15px 0;
 scroll-behavior:smooth
}
#messages::-webkit-scrollbar{width:6px}
#messages::-webkit-scrollbar-thumb{background:#7133a1;border-radius:10px}
.msg{
 position:relative;max-width:85%;
 background:linear-gradient(120deg,#291b3d,#1b1428);
 border-right:3px solid #b36cff;padding:12px;border-radius:12px;
 margin:10px 0;animation:slideRight .4s both;
 transition:.25s
}
.msg:hover{transform:translateX(-3px);box-shadow:0 0 18px #9333ea22}
.msg.mine{
 margin-right:auto;border-right:0;border-left:3px solid #8b5cf6;
 background:linear-gradient(120deg,#21182f,#29203c);
 animation:slideLeft .4s both
}
.msg b{display:block;color:#d5a8ff;margin-bottom:6px;font-size:12px}
.msg p{margin:0;overflow-wrap:anywhere;line-height:1.7}
.msg small{display:block;color:#9989a8;margin-top:7px;font-size:10px}
.msg img{
 display:block;max-width:100%;max-height:320px;border-radius:10px;
 margin-top:8px;animation:reveal .6s both;cursor:pointer
}
.row,.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.row input{flex:1;min-width:0}
.secondary{background:linear-gradient(110deg,#21182d,#39234f)}
.profile-card{
 display:flex;align-items:center;gap:13px;padding:15px;margin:12px 0;
 background:linear-gradient(120deg,#251333,#100b19);
 border:1px solid #a855f755;border-radius:15px;
 animation:slideRight .8s both,pulse 5s infinite
}
.profile-avatar{width:53px;height:53px;border-radius:17px;font-size:20px}
.profile-info{flex:1}.profile-info b{color:#e9c7ff}
.profile-info p{margin:6px 0;color:#a99bb8;font-size:11px}
.profile-tag{
 display:inline-block;padding:5px 10px;border:1px solid #a855f7;
 border-radius:20px;color:#d8a5ff;font-size:10px;
 animation:borderGlow 3s infinite
}
#adminPanel{
 border-color:#c084fc88;
 box-shadow:0 0 25px #9333ea22,inset 0 0 20px #9333ea0b;
 animation:enter .7s both,pulse 4s infinite
}
#announcementBanner{
 margin:12px 0;color:#e9c7ff;text-align:center;
 border-color:#c084fc;animation:reveal .6s both,pulse 4s infinite
}
footer{position:relative;z-index:1;text-align:center;color:#685c77;font-size:10px;margin:24px}
#toast{
 position:fixed;bottom:25px;left:50%;transform:translate(-50%,30px);
 z-index:30;background:#251333;border:1px solid #c084fc;
 color:#f3e8ff;padding:12px 20px;border-radius:12px;
 opacity:0;pointer-events:none;transition:.35s;
 box-shadow:0 0 25px #9333ea55
}
#toast.show{opacity:1;transform:translate(-50%,0)}
@media(max-width:700px){
 .layout{grid-template-columns:1fr}
 .members{order:2}
 #messages{height:340px}
 main{margin:15px auto}
 .panel{padding:16px}
 #login{margin:35px auto;padding:23px}
 header span{font-size:9px}
}
@media(prefers-reduced-motion:reduce){
 *,*:before,*:after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
}
</style>
</head>
<body>
<div id="particles"></div>
<header>
 <div class="logo">DARK</div>
 <span>PRIVATE NETWORK | ELITE CHAT</span>
</header>
<main>
<section class="panel" id="login">
 <div class="logo" style="text-align:center;font-size:48px">DARK</div>
 <h1>DARK ELITE</h1>
 <p class="hint">PRIVATE ACCESS ONLY · دخول خاص</p>
 <input id="username" placeholder="DARK أو SHANX" autocomplete="username">
 <input id="password" type="password" placeholder="كلمة المرور" autocomplete="current-password">
 <button class="wide" onclick="loginUser()">LOGIN | تسجيل الدخول</button>
 <div id="notice"></div>
</section>

<section id="chat" class="hidden">
 <div class="layout">
  <aside class="panel members">
   <h3>◈ أعضاء الشبكة</h3>
   <div class="member">
    <div class="avatar">D</div>
    <div class="member-info"><b>DARK</b><div class="status offline" id="status-DARK">● غير متصل</div></div>
   </div>
   <div class="member">
    <div class="avatar">S</div>
    <div class="member-info"><b>SHANX</b><div class="status offline" id="status-SHANX">● غير متصل</div></div>
   </div>
   <p class="hint">DARK PRIVATE MEMBERS</p>
  </aside>

  <section class="panel" id="chatPanel">
   <div class="chat-title"><h1>PRIVATE CHAT</h1><span id="welcome" class="hint"></span></div>

   <div class="profile-card">
    <div class="profile-avatar" id="myAvatar">D</div>
    <div class="profile-info">
     <b id="profileName">DARK</b>
     <p>PRIVATE NETWORK MEMBER</p>
     <span class="profile-tag" id="profileRank">ADMINISTRATOR 👑</span>
    </div>
    <span class="green">● ONLINE</span>
   </div>

   <section id="adminPanel" class="panel hidden" style="margin:15px 0">
    <h2 style="color:#d8a5ff">👑 DARK ADMIN PANEL</h2>
    <p id="adminStats" class="hint">جاري التحميل...</p>
    <input id="announcementInput" placeholder="اكتب إعلاناً">
    <div class="actions">
     <button onclick="sendAnnouncement()">📢 إرسال الإعلان</button>
     <button class="secondary" id="maintenanceButton" onclick="toggleMaintenance()">تشغيل الصيانة</button>
    </div>
   </section>

   <div id="announcementBanner" class="panel hidden"></div>
   <div id="messages"></div>

   <div class="row">
    <input id="message" placeholder="اكتب رسالتك..." onkeydown="if(event.key==='Enter')sendMessage()">
    <button onclick="sendMessage()">إرسال</button>
   </div>

   <div class="actions">
    <input id="imageFile" type="file" accept="image/png,image/jpeg,image/webp" hidden onchange="sendImage()">
    <button class="secondary" onclick="document.getElementById('imageFile').click()">📷 إرسال صورة</button>
    <span id="imageStatus" class="hint"></span>
   </div>

   <div class="actions">
    <button class="secondary" id="soundButton" onclick="toggleSound()">🔔 الصوت: يعمل</button>
    <button class="secondary" onclick="refresh()">↻ تحديث</button>
    <button onclick="logout()">LOGOUT | خروج</button>
   </div>
   <p class="hint">DARK ELITE NETWORK · اتصال خاص</p>
  </section>
 </div>
</section>
</main>
<footer>© DARK PRIVATE NETWORK</footer>
<div id="toast"></div>

<script>
let token="",user="",lastId=0,soundEnabled=true,audioContext=null;
let toastTimer=null;

function createParticles(){
 const area=document.getElementById("particles");
 for(let i=0;i<22;i++){
  const p=document.createElement("i");
  p.className="particle";
  p.style.left=Math.random()*100+"%";
  p.style.top=(50+Math.random()*70)+"%";
  p.style.animationDuration=(9+Math.random()*13)+"s";
  p.style.animationDelay=(-Math.random()*15)+"s";
  p.style.opacity=".5";
  area.appendChild(p);
 }
}
createParticles();

function toast(message){
 const t=document.getElementById("toast");
 t.textContent=message;
 t.classList.add("show");
 clearTimeout(toastTimer);
 toastTimer=setTimeout(()=>t.classList.remove("show"),2500);
}

async function api(path,options={}){
 options.headers={
  ...(options.headers||{}),
  ...(token?{"Authorization":"Bearer "+token}:{})
 };
 return fetch(path,options);
}

function playSound(){
 if(!soundEnabled)return;
 try{
  const C=window.AudioContext||window.webkitAudioContext;
  if(!C)return;
  audioContext=audioContext||new C();
  if(audioContext.state==="suspended")audioContext.resume();
  const o=audioContext.createOscillator();
  const g=audioContext.createGain();
  o.frequency.value=700;
  g.gain.value=.06;
  o.connect(g);g.connect(audioContext.destination);
  o.start();o.stop(audioContext.currentTime+.13);
 }catch(e){}
}

function toggleSound(){
 soundEnabled=!soundEnabled;
 document.getElementById("soundButton").textContent=
 soundEnabled?"🔔 الصوت: يعمل":"🔕 الصوت: مغلق";
}

async function loginUser(){
 const u=document.getElementById("username").value.trim().toUpperCase();
 const p=document.getElementById("password").value;
 const n=document.getElementById("notice");
 if(!u||!p){n.textContent="أدخل اسم المستخدم وكلمة المرور";return}
 try{
  const r=await fetch("/login",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({user:u,password:p})
  });
  const d=await r.json();
  if(!r.ok)throw Error(d.error||"تعذر الدخول");

  token=d.token;user=u;lastId=0;
  document.getElementById("login").classList.add("hidden");
  const chat=document.getElementById("chat");
  chat.classList.remove("hidden");
  chat.style.animation="none";
  void chat.offsetWidth;
  chat.style.animation="enter .8s both";

  document.getElementById("welcome").textContent="أهلاً "+user;
  document.getElementById("profileName").textContent=user;
  document.getElementById("myAvatar").textContent=user[0];
  document.getElementById("profileRank").textContent=
   user==="DARK"?"ADMINISTRATOR 👑":"MEMBER ✦";
  document.getElementById("adminPanel").classList.toggle("hidden",user!=="DARK");
  n.textContent="";
  playSound();
  toast("مرحباً بك في DARK ELITE");
  await refresh();
  await refreshMembers();
  await refreshAnnouncement();
  await refreshAdmin();
 }catch(e){n.textContent=e.message}
}

async function refresh(){
 if(!token)return;
 try{
  const r=await api("/messages");
  if(!r.ok)return;
  const data=await r.json();
  const box=document.getElementById("messages");
  if(!data.length){
   if(lastId===0)box.innerHTML='<p class="hint">لا توجد رسائل بعد... ابدأ المحادثة ✦</p>';
   return;
  }
  const newest=data[data.length-1].id;
  if(newest===lastId)return;
  const old=lastId;
  box.replaceChildren();

  data.forEach(m=>{
   const item=document.createElement("div");
   item.className="msg"+(m.user===user?" mine":"");
   const name=document.createElement("b");
   name.textContent=m.user;
   item.append(name);

   if(m.text){
    const p=document.createElement("p");
    p.textContent=m.text;
    item.append(p);
   }
   if(m.image){
    const img=document.createElement("img");
    img.src=m.image;img.alt="صورة";img.loading="lazy";
    item.append(img);
   }
   const t=document.createElement("small");
   t.textContent=m.time;
   item.append(t);
   box.append(item);
   if(old&&m.id>old&&m.user!==user)playSound();
  });
  box.scrollTop=box.scrollHeight;
  lastId=newest;
 }catch(e){}
}

async function refreshMembers(){
 if(!token)return;
 try{
  const r=await api("/members");
  if(!r.ok)return;
  (await r.json()).members.forEach(m=>{
   const e=document.getElementById("status-"+m.user);
   if(e){
    e.textContent=m.online?"● متصل الآن":"● غير متصل";
    e.className="status "+(m.online?"green":"offline");
   }
  });
 }catch(e){}
}

async function sendMessage(){
 const i=document.getElementById("message");
 const text=i.value.trim();
 if(!text||!token)return;
 i.value="";
 const r=await api("/send",{
  method:"POST",
  headers:{"Content-Type":"application/json"},
  body:JSON.stringify({text})
 });
 if(!r.ok){
  toast(r.status===503?"الموقع في وضع الصيانة":"تعذر الإرسال");
  i.value=text;
  return;
 }
 await refresh();
}

async function sendImage(){
 const f=document.getElementById("imageFile");
 const s=document.getElementById("imageStatus");
 const file=f.files[0];
 if(!file||!token)return;

 if(!["image/png","image/jpeg","image/webp"].includes(file.type)||file.size>700*1024){
  alert("اختر PNG أو JPG أو WEBP بحجم أقل من 700KB");
  f.value="";
  return;
 }

 s.textContent="جاري الإرسال...";
 try{
  const data=await new Promise((ok,no)=>{
   const rd=new FileReader();
   rd.onload=()=>ok(rd.result);
   rd.onerror=no;
   rd.readAsDataURL(file);
  });
  const r=await api("/send",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({image:data})
  });
  if(!r.ok)throw Error("تعذر إرسال الصورة");
  await refresh();
  s.textContent="تم إرسال الصورة";
  toast("تم إرسال الصورة");
 }catch(e){alert(e.message)}
 finally{
  f.value="";
  setTimeout(()=>s.textContent="",2500);
 }
}

async function logout(){
 if(token)try{await api("/logout",{method:"POST"})}catch(e){}
 token="";user="";lastId=0;
 document.getElementById("chat").classList.add("hidden");
 document.getElementById("login").classList.remove("hidden");
 document.getElementById("password").value="";
 document.getElementById("announcementBanner").classList.add("hidden");
 document.getElementById("messages").replaceChildren();
 toast("تم تسجيل الخروج");
}

async function refreshAdmin(){
 if(!token||user!=="DARK")return;
 try{
  const r=await api("/admin/stats");
  if(!r.ok)return;
  const d=await r.json();
  document.getElementById("adminStats").textContent=
   "المتصلون: "+d.online+
   " | الرسائل: "+d.messages+
   " | الصيانة: "+(d.maintenance?"مفعلة":"متوقفة");
  document.getElementById("maintenanceButton").textContent=
   d.maintenance?"⛔ إيقاف الصيانة":"🛠️ تشغيل الصيانة";
 }catch(e){}
}

async function sendAnnouncement(){
 const i=document.getElementById("announcementInput");
 const text=i.value.trim();
 if(!text)return;
 const r=await api("/admin/announcement",{
  method:"POST",
  headers:{"Content-Type":"application/json"},
  body:JSON.stringify({text})
 });
 if(!r.ok){toast("تعذر إرسال الإعلان");return}
 i.value="";
 await refreshAnnouncement();
 toast("تم نشر الإعلان");
}

async function refreshAnnouncement(){
 if(!token)return;
 try{
  const r=await api("/announcement");
  if(!r.ok)return;
  const d=await r.json();
  const b=document.getElementById("announcementBanner");
  b.textContent=d.text?"📢 إعلان الإدارة: "+d.text:"";
  b.classList.toggle("hidden",!d.text);
 }catch(e){}
}

async function toggleMaintenance(){
 const r=await api("/admin/stats");
 if(!r.ok)return;
 const d=await r.json();
 const result=await api("/admin/maintenance",{
  method:"POST",
  headers:{"Content-Type":"application/json"},
  body:JSON.stringify({enabled:!d.maintenance})
 });
 if(!result.ok){toast("تعذر تغيير وضع الصيانة");return}
 await refreshAdmin();
 toast(d.maintenance?"تم إيقاف الصيانة":"تم تشغيل الصيانة");
}

document.getElementById("password").addEventListener("keydown",e=>{
 if(e.key==="Enter")loginUser();
});

setInterval(refresh,1800);
setInterval(refreshMembers,5000);
setInterval(refreshAnnouncement,4000);
setInterval(refreshAdmin,5000);
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, ctype="application/json; charset=utf-8"):
        raw = data if isinstance(data, bytes) else data.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def body(self):
        size = int(self.headers.get("Content-Length", "0"))
        if size > 1000000:
            raise ValueError()
        return json.loads(self.rfile.read(size) or b"{}")

    def current_user(self):
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return None
        with lock:
            s = sessions.get(auth[7:])
            if not s:
                return None
            s["last_seen"] = time.time()
            return s["user"]

    def do_GET(self):
        if self.path == "/":
            self.reply(200, PAGE, "text/html; charset=utf-8")
            return

        user = self.current_user()
        if not user:
            self.reply(401, '{"error":"unauthorized"}')
            return

        if self.path == "/messages":
            with lock:
                data = json.dumps(messages, ensure_ascii=False)
            self.reply(200, data)

        elif self.path == "/members":
            now = time.time()
            with lock:
                active = {
                    s["user"] for s in sessions.values()
                    if now - s["last_seen"] < 20
                }
            self.reply(200, json.dumps({
                "members": [
                    {"user": n, "online": n in active}
                    for n in ("DARK", "SHANX")
                ]
            }))

        elif self.path == "/announcement":
            with lock:
                data = json.dumps({"text": announcement}, ensure_ascii=False)
            self.reply(200, data)

        elif self.path == "/admin/stats":
            if user != "DARK":
                self.reply(403, '{"error":"admin only"}')
                return
            now = time.time()
            with lock:
                active = {
                    s["user"] for s in sessions.values()
                    if now - s["last_seen"] < 20
                }
                data = json.dumps({
                    "online": len(active),
                    "messages": len(messages),
                    "maintenance": maintenance
                })
            self.reply(200, data)

        else:
            self.reply(404, '{"error":"not found"}')

    def do_POST(self):
        global next_id, announcement, maintenance

        try:
            p = self.body()
        except Exception:
            self.reply(400, '{"error":"bad request"}')
            return

        if self.path == "/login":
            u = str(p.get("user", "")).upper()
            expected = (
                DARK_PASSWORD if u == "DARK"
                else SHANX_PASSWORD if u == "SHANX"
                else ""
            )
            if not expected or not hmac.compare_digest(
                str(p.get("password", "")), expected
            ):
                self.reply(401, json.dumps({
                    "error": "اسم المستخدم أو كلمة المرور غير صحيحة"
                }, ensure_ascii=False))
                return

            token = secrets.token_urlsafe(32)
            with lock:
                sessions[token] = {
                    "user": u,
                    "last_seen": time.time()
                }
            self.reply(200, json.dumps({"token": token}))
            return

        user = self.current_user()
        if not user:
            self.reply(401, '{"error":"unauthorized"}')
            return

        if self.path == "/send":
            with lock:
                blocked = maintenance and user != "DARK"
            if blocked:
                self.reply(503, '{"error":"maintenance"}')
                return

            text = str(p.get("text", "")).strip()
            img = p.get("image", "")
            safe = ""

            if img:
                if not isinstance(img, str) or not img.startswith((
                    "data:image/png;base64,",
                    "data:image/jpeg;base64,",
                    "data:image/webp;base64,"
                )):
                    self.reply(400, '{"error":"invalid image"}')
                    return
                try:
                    decoded = base64.b64decode(
                        img.split(",", 1)[1], validate=True
                    )
                    if len(decoded) > 700 * 1024:
                        raise ValueError()
                    safe = img
                except Exception:
                    self.reply(400, '{"error":"invalid image"}')
                    return

            if not text and not safe:
                self.reply(400, '{"error":"empty"}')
                return

            with lock:
                messages.append({
                    "id": next_id,
                    "user": user,
                    "text": text[:1000],
                    "image": safe,
                    "time": datetime.now().strftime("%H:%M")
                })
                next_id += 1
                del messages[:-500]

            self.reply(200, '{"ok":true}')

        elif self.path == "/admin/announcement":
            if user != "DARK":
                self.reply(403, '{"error":"admin only"}')
                return

            msg = str(p.get("text", "")).strip()[:300]
            if not msg:
                self.reply(400, '{"error":"empty"}')
                return

            with lock:
                announcement = msg
            self.reply(200, '{"ok":true}')

        elif self.path == "/admin/maintenance":
            if user != "DARK":
                self.reply(403, '{"error":"admin only"}')
                return

            with lock:
                maintenance = p.get("enabled") is True
            self.reply(200, '{"ok":true}')

        elif self.path == "/logout":
            auth = self.headers.get("Authorization", "")
            with lock:
                sessions.pop(
                    auth[7:] if auth.startswith("Bearer ") else "",
                    None
                )
            self.reply(200, '{"ok":true}')

        else:
            self.reply(404, '{"error":"not found"}')

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("DARK CHAT listening on", PORT)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
