import os
import json
import base64
import hmac
import secrets
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8000"))
DARK_PASSWORD = os.environ.get("DARK_PASSWORD", "")
SHANX_PASSWORD = os.environ.get("SHANX_PASSWORD", "")

if not DARK_PASSWORD or not SHANX_PASSWORD:
    raise RuntimeError("Set DARK_PASSWORD and SHANX_PASSWORD in environment variables.")

messages = []
sessions = {}
lock = threading.Lock()
next_message_id = 1
announcement = ""
maintenance = False

PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DARK | ELITE CHAT</title>
<style>
*{box-sizing:border-box}
body{
 margin:0;min-height:100vh;color:#fff;
 background:radial-gradient(ellipse at 50% 0%,#301044 0%,#100b19 45%,#07060b 100%);
 font-family:Tahoma,Arial;overflow-x:hidden
}
body:before{
 content:"";position:fixed;inset:0;pointer-events:none;
 background:linear-gradient(120deg,transparent 30%,#a855f710 50%,transparent 70%);
 background-size:200% 200%;animation:shine 9s linear infinite
}
@keyframes shine{0%{background-position:200% 0}100%{background-position:-200% 0}}
@keyframes pulse{50%{text-shadow:0 0 35px #c084fc,0 0 70px #9333ea}}
@keyframes appear{from{opacity:0;transform:translateY(15px) scale(.98)}to{opacity:1;transform:translateY(0) scale(1)}}
@keyframes glow{50%{box-shadow:0 0 35px #a855f755}}

header{
 position:sticky;top:0;z-index:5;padding:17px 5%;
 display:flex;justify-content:space-between;align-items:center;
 background:#0b0814dd;backdrop-filter:blur(15px);
 border-bottom:1px solid #a855f744
}
.logo{
 position:relative;display:inline-flex;align-items:center;gap:9px;
 font-size:29px;font-weight:900;letter-spacing:5px;color:#e9c7ff;
 text-shadow:0 0 10px #c084fc,0 0 24px #9333ea;
 animation:logoPulse 2.8s ease-in-out infinite
}
.logo:before{
 content:"D";display:grid;place-items:center;width:38px;height:38px;
 border:1px solid #d8a5ff;border-radius:11px;
 background:linear-gradient(145deg,#542078,#170d25);
 box-shadow:0 0 12px #a855f7aa,inset 0 0 12px #a855f744;
 letter-spacing:0;font-size:23px;
 animation:emblemGlow 2.8s ease-in-out infinite
}
@keyframes logoPulse{
 0%,100%{text-shadow:0 0 8px #c084fc,0 0 18px #9333ea}
 50%{text-shadow:0 0 15px #e9c7ff,0 0 35px #a855f7,0 0 55px #7e22ce}
}
@keyframes emblemGlow{
 0%,100%{box-shadow:0 0 10px #a855f788,inset 0 0 8px #a855f733;transform:scale(1)}
 50%{box-shadow:0 0 22px #c084fcbb,inset 0 0 15px #a855f766;transform:scale(1.04)}
}
header span{font-size:12px;color:#bda6d3}
main{max-width:1100px;margin:35px auto;padding:15px}
.panel{
 background:linear-gradient(145deg,#1d152bdf,#100d19f5);
 border:1px solid #a855f755;border-radius:20px;padding:24px;
 box-shadow:0 15px 60px #0008,0 0 25px #9333ea15;
 backdrop-filter:blur(15px)
}
h1{color:#d8a5ff;text-align:center;letter-spacing:2px}
.hint{text-align:center;color:#a99bb8;font-size:12px;line-height:1.8}
input{
 width:100%;padding:14px;margin:8px 0;background:#0b0912;
 border:1px solid #56346c;border-radius:10px;color:white;outline:none
}
input:focus{border-color:#c084fc;box-shadow:0 0 15px #9333ea55}
button{
 padding:12px 17px;border:1px solid #c084fc44;border-radius:10px;
 background:linear-gradient(110deg,#6822a0,#a855f7);
 color:white;font-weight:bold;cursor:pointer;transition:.25s
}
button:hover{transform:translateY(-2px);box-shadow:0 0 20px #a855f777}
.wide{width:100%;margin-top:12px}
.hidden{display:none!important}
#notice{color:#ff9999;text-align:center;min-height:24px}
.layout{display:grid;grid-template-columns:245px 1fr;gap:17px}
.members h3{color:#d8a5ff;margin-top:0}
.member{
 display:flex;align-items:center;gap:12px;padding:13px;
 margin:10px 0;background:#0e0b17;border:1px solid #ffffff12;
 border-radius:12px;transition:.3s
}
.member:hover{border-color:#a855f7;transform:translateX(-3px)}
.avatar{
 width:42px;height:42px;border-radius:13px;
 display:grid;place-items:center;font-weight:bold;
 background:linear-gradient(140deg,#6822a0,#c084fc);
 box-shadow:0 0 15px #9333ea55
}
.member-info{flex:1}
.member-info b{display:block;font-size:13px}
.status{font-size:10px;color:#aaa;margin-top:5px}
.green{color:#4ade80}
.offline{color:#777}
.chat-title{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
#messages{
 height:390px;overflow-y:auto;background:#0b0912;
 border:1px solid #ffffff12;border-radius:14px;padding:13px;margin:15px 0
}
.msg{
 max-width:85%;background:linear-gradient(120deg,#291b3d,#1b1428);
 border-right:3px solid #b36cff;padding:12px;
 border-radius:12px;margin:10px 0;animation:appear .3s ease
}
.msg.mine{margin-right:auto;border-right:0;border-left:3px solid #8b5cf6;background:#211b35}
.msg b{display:block;color:#d5a8ff;margin-bottom:6px;font-size:12px}
.msg p{margin:0;overflow-wrap:anywhere;line-height:1.6}
.msg small{display:block;color:#9989a8;margin-top:7px;font-size:10px}
.msg img{display:block;max-width:100%;max-height:320px;border-radius:10px;margin-top:8px;border:1px solid #a855f755;object-fit:contain}
.row{display:flex;gap:8px}
.row input{flex:1;min-width:0}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:13px}
.secondary{background:#21182d}
#typing{font-size:11px;color:#b88add;min-height:18px}

.login-logo{
 position:relative;display:flex;align-items:center;justify-content:center;gap:13px;
 text-align:center;font-size:48px;font-weight:900;color:#e9c7ff;letter-spacing:8px;
 text-shadow:0 0 12px #c084fc,0 0 30px #9333ea;
 animation:logoPulse 2.8s ease-in-out infinite
}
.login-logo:before{
 content:"D";display:grid;place-items:center;width:58px;height:58px;
 border:1px solid #d8a5ff;border-radius:16px;letter-spacing:0;font-size:34px;
 background:linear-gradient(145deg,#542078,#170d25);
 box-shadow:0 0 18px #a855f7aa,inset 0 0 15px #a855f744;
 animation:emblemGlow 2.8s ease-in-out infinite
}
footer{text-align:center;color:#685c77;font-size:10px;margin:24px}

@media(prefers-reduced-motion:reduce){
 *,*:before,*:after{animation:none!important;transition:none!important}
}
@media(max-width:700px){
 .layout{grid-template-columns:1fr}
 .members{order:2}
 #messages{height:340px}
 main{margin:15px auto}
 header span{font-size:10px}
 .panel{padding:17px}
}
</style>
</head>
<body>
<header>
 <div class="logo">DARK</div>
 <span>PRIVATE NETWORK | ELITE CHAT</span>
</header>
<main>
<section class="panel" id="login">
 <div class="login-logo">DARK</div>
 <h1>DARK ELITE</h1>
 <p class="hint">PRIVATE ACCESS ONLY · دخول خاص</p>
 <input id="username" placeholder="اسم المستخدم: DARK أو SHANX">
 <input id="password" type="password" placeholder="كلمة المرور">
 <button class="wide" onclick="loginUser()">LOGIN | تسجيل الدخول</button>
 <div id="notice"></div>
</section>
<section id="chat" class="hidden">
 <div class="layout">
  <aside class="panel members">
   <h3>◈ أعضاء الشبكة</h3>
   <div class="member">
    <div class="avatar">D</div>
    <div class="member-info">
     <b>DARK</b>
     <div class="status offline" id="status-DARK">● غير متصل</div>
    </div>
   </div>
   <div class="member">
    <div class="avatar">S</div>
    <div class="member-info">
     <b>SHANX</b>
     <div class="status offline" id="status-SHANX">● غير متصل</div>
    </div>
   </div>
   <p class="hint">DARK PRIVATE MEMBERS</p>
  </aside>
  <section class="panel">
   <div class="chat-title">
    <h1>PRIVATE CHAT</h1>
    <span id="welcome" class="hint"></span>
   </div>
   <div id="typing"></div>

   <section id="adminPanel" class="panel hidden" style="margin:15px 0">
    <h2 style="color:#d8a5ff;margin-top:0">👑 DARK ADMIN PANEL</h2>
    <p id="adminStats" class="hint">جاري تحميل الإحصائيات...</p>
    <input id="announcementInput" placeholder="اكتب إعلاناً يظهر للطرفين">
    <div class="actions">
     <button onclick="sendAnnouncement()">📢 إرسال الإعلان</button>
     <button class="secondary" id="maintenanceButton" onclick="toggleMaintenance()">تشغيل الصيانة</button>
    </div>
   </section>

   <div id="announcementBanner" class="panel hidden" style="margin:0 0 12px;border-color:#c084fc;color:#f0d9ff"></div>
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
<script>
let token="",user="",lastId=0,soundEnabled=true,audioContext=null;

async function api(path,options={}){
 options.headers={...(options.headers||{}),...(token?{"Authorization":"Bearer "+token}:{})};
 return fetch(path,options);
}

function playSound(){
 if(!soundEnabled)return;
 try{
  const C=window.AudioContext||window.webkitAudioContext;
  if(!C)return;
  audioContext=audioContext||new C();
  if(audioContext.state==="suspended")audioContext.resume();
  const osc=audioContext.createOscillator();
  const gain=audioContext.createGain();
  osc.type="sine";
  osc.frequency.setValueAtTime(740,audioContext.currentTime);
  osc.frequency.exponentialRampToValueAtTime(520,audioContext.currentTime+.16);
  gain.gain.setValueAtTime(.12,audioContext.currentTime);
  gain.gain.exponentialRampToValueAtTime(.001,audioContext.currentTime+.2);
  osc.connect(gain);gain.connect(audioContext.destination);
  osc.start();osc.stop(audioContext.currentTime+.2);
 }catch(e){}
}

function toggleSound(){
 soundEnabled=!soundEnabled;
 const b=document.getElementById("soundButton");
 b.textContent=soundEnabled?"🔔 الصوت: يعمل":"🔕 الصوت: مغلق";
 if(soundEnabled)playSound();
}

async function loginUser(){
 const u=document.getElementById("username").value.trim().toUpperCase();
 const p=document.getElementById("password").value;
 const notice=document.getElementById("notice");
 try{
  const r=await fetch("/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user:u,password:p})});
  const d=await r.json();
  if(!r.ok)throw new Error(d.error||"تعذر تسجيل الدخول");
  token=d.token;user=u;lastId=0;
  document.getElementById("login").classList.add("hidden");
  document.getElementById("chat").classList.remove("hidden");
  document.getElementById("welcome").textContent="أهلاً "+user;
  notice.textContent="";
  await refresh();
  await refreshMembers();

  if(user === "DARK"){
   document.getElementById("adminPanel").classList.remove("hidden");
   await refreshAdmin();
  } else {
   document.getElementById("adminPanel").classList.add("hidden");
  }
  await refreshAnnouncement();

 }catch(e){notice.textContent=e.message}
}

async function refresh(){
 if(!token)return;
 try{
  const r=await api("/messages");
  if(!r.ok)return;
  const data=await r.json();
  const box=document.getElementById("messages");
  if(data.length===0){
   if(lastId===0)box.innerHTML='<p class="hint">لا توجد رسائل بعد... ابدأ المحادثة ✦</p>';
   return;
  }
  const newest=data[data.length-1].id||0;
  if(newest===lastId)return;
  const oldLast=lastId;
  box.replaceChildren();
  data.forEach(m=>{
   const item=document.createElement("div");
   item.className="msg"+(m.user===user?" mine":"");
   const name=document.createElement("b");
   name.textContent=m.user;
   item.append(name);
   if(m.text){
    const body=document.createElement("p");
    body.textContent=m.text;
    item.append(body);
   }
   if(m.image){
    const picture=document.createElement("img");
    picture.src=m.image;
    picture.alt="صورة مرسلة";
    picture.loading="lazy";
    item.append(picture);
   }
   const time=document.createElement("small");
   time.textContent=m.time;
   item.append(time);
   box.appendChild(item);
   if(oldLast>0 && m.id>oldLast && m.user!==user)playSound();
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
  const d=await r.json();
  d.members.forEach(m=>{
   const el=document.getElementById("status-"+m.user);
   if(el){
    el.textContent=m.online?"● متصل الآن":"● غير متصل";
    el.className="status "+(m.online?"green":"offline");
   }
  });
 }catch(e){}
}

async function sendMessage(){
 const input=document.getElementById("message");
 const text=input.value.trim();
 if(!text||!token)return;
 input.value="";
 const r=await api("/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text})});
 if(!r.ok){
  alert(r.status===503?"الموقع في وضع الصيانة":"تعذر إرسال الرسالة");
  return;
 }
 await refresh();
}

async function sendImage(){
 const picker=document.getElementById("imageFile");
 const status=document.getElementById("imageStatus");
 const file=picker.files[0];
 if(!file||!token)return;

 if(!["image/png","image/jpeg","image/webp"].includes(file.type)){
  alert("اختر صورة PNG أو JPG أو WEBP");
  picker.value="";
  return;
 }

 if(file.size>700*1024){
  alert("حجم الصورة كبير. الحد الأقصى 700 كيلوبايت");
  picker.value="";
  return;
 }

 status.textContent="جاري إرسال الصورة...";
 try{
  const dataUrl=await new Promise((resolve,reject)=>{
   const reader=new FileReader();
   reader.onload=()=>resolve(reader.result);
   reader.onerror=()=>reject(new Error("تعذرت قراءة الصورة"));
   reader.readAsDataURL(file);
  });
  const r=await api("/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({image:dataUrl})});
  if(!r.ok)throw new Error(r.status===503?"الموقع في وضع الصيانة":"تعذر إرسال الصورة");
  await refresh();
  status.textContent="تم إرسال الصورة";
 }catch(e){
  status.textContent="";
  alert(e.message||"تعذر إرسال الصورة");
 }finally{
  picker.value="";
  setTimeout(()=>{status.textContent=""},2500);
 }
}

async function logout(){
 if(token){try{await api("/logout",{method:"POST"})}catch(e){}}
 token="";user="";lastId=0;
 document.getElementById("chat").classList.add("hidden");
 document.getElementById("login").classList.remove("hidden");
 document.getElementById("password").value="";
 document.getElementById("adminPanel").classList.add("hidden");
 document.getElementById("announcementBanner").classList.add("hidden");
}

async function refreshAdmin(){
 if(!token || user !== "DARK") return;
 try{
  const r=await api("/admin/stats");
  if(!r.ok) return;
  const d=await r.json();
  document.getElementById("adminStats").textContent =
   "المتصلون: " + d.online + " | الرسائل: " + d.messages +
   " | الصيانة: " + (d.maintenance ? "مفعلة" : "متوقفة");
  document.getElementById("maintenanceButton").textContent =
   d.maintenance ? "⛔ إيقاف الصيانة" : "🛠️ تشغيل الصيانة";
 }catch(e){}
}

async function sendAnnouncement(){
 const input=document.getElementById("announcementInput");
 const text=input.value.trim();
 if(!text)return;

 try{
  const r=await api("/admin/announcement",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({text})
  });
  if(!r.ok)throw new Error("تعذر إرسال الإعلان");
  input.value="";
  await refreshAnnouncement();
  alert("تم إرسال الإعلان للطرفين");
 }catch(e){alert(e.message||"حدث خطأ");}
}

async function refreshAnnouncement(){
 if(!token)return;
 try{
  const r=await api("/announcement");
  if(!r.ok)return;
  const d=await r.json();
  const box=document.getElementById("announcementBanner");
  box.textContent=d.text?"📢 إعلان الإدارة: "+d.text:"";
  box.classList.toggle("hidden",!d.text);
 }catch(e){}
}

async function toggleMaintenance(){
 if(user!=="DARK")return;
 try{
  const r=await api("/admin/stats");
  if(!r.ok)throw new Error("غير مصرح");
  const d=await r.json();
  const result=await api("/admin/maintenance",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({enabled:!d.maintenance})
  });
  if(!result.ok)throw new Error("تعذر تغيير وضع الصيانة");
  await refreshAdmin();
 }catch(e){alert(e.message||"حدث خطأ");}
}

setInterval(refresh,1500);
setInterval(refreshMembers,5000);
setInterval(refreshAnnouncement,3000);
setInterval(refreshAdmin,5000);
</script>
</body>
</html>"""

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
        if size > 1000000:
            raise ValueError("request too large")
        return json.loads(self.rfile.read(size) or b"{}")

    def current_user(self):
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return None
        token = auth[7:]
        with lock:
            session = sessions.get(token)
            if not session:
                return None
            session["last_seen"] = time.time()
            return session["user"]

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

        elif self.path == "/members":
            user = self.current_user()
            if not user:
                self.reply(401, '{"error":"unauthorized"}')
                return
            now = time.time()
            with lock:
                active = {
                    s["user"] for s in sessions.values()
                    if now - s["last_seen"] < 20
                }
            result = {"members": [
                {"user": name, "online": name in active}
                for name in ("DARK", "SHANX")
            ]}
            self.reply(200, json.dumps(result))

        elif self.path == "/admin/stats":
            user = self.current_user()
            if user != "DARK":
                self.reply(403, '{"error":"admin only"}')
                return
            now = time.time()
            with lock:
                active = {
                    s["user"] for s in sessions.values()
                    if now - s["last_seen"] < 20
                }
                result = {
                    "online": len(active),
                    "messages": len(messages),
                    "maintenance": maintenance
                }
            self.reply(200, json.dumps(result))

        elif self.path == "/announcement":
            user = self.current_user()
            if not user:
                self.reply(401, '{"error":"unauthorized"}')
                return
            with lock:
                result = {"text": announcement}
            self.reply(200, json.dumps(result, ensure_ascii=False))

        else:
            self.reply(404, '{"error":"not found"}')

    def do_POST(self):
        global next_message_id, announcement, maintenance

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
                sessions[token] = {"user": user, "last_seen": time.time()}

            self.reply(200, json.dumps({"token": token}))

        elif self.path == "/send":
            user = self.current_user()
            text = str(payload.get("text", "")).strip()
            image_data = payload.get("image", "")

            if not user:
                self.reply(401, '{"error":"unauthorized"}')
                return

            with lock:
                blocked = maintenance and user != "DARK"

            if blocked:
                self.reply(503, '{"error":"maintenance"}')
                return

            safe_image = ""

            if image_data:
                if not isinstance(image_data, str):
                    self.reply(400, '{"error":"invalid image"}')
                    return

                allowed_types = (
                    "data:image/png;base64,",
                    "data:image/jpeg;base64,",
                    "data:image/webp;base64,"
                )

                if not image_data.startswith(allowed_types):
                    self.reply(400, '{"error":"unsupported image type"}')
                    return

                try:
                    encoded = image_data.split(",", 1)[1]
                    decoded = base64.b64decode(encoded, validate=True)
                    if len(decoded) > 700 * 1024:
                        raise ValueError("image too large")
                    safe_image = image_data
                except Exception:
                    self.reply(400, '{"error":"invalid or oversized image"}')
                    return

            if not text and not safe_image:
                self.reply(400, '{"error":"empty message"}')
                return

            with lock:
                messages.append({
                    "id": next_message_id,
                    "user": user,
                    "text": text[:1000],
                    "image": safe_image,
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                next_message_id += 1
                del messages[:-500]

            self.reply(200, '{"ok":true}')

        elif self.path == "/admin/announcement":
            user = self.current_user()

            if user != "DARK":
                self.reply(403, '{"error":"admin only"}')
                return

            message = str(payload.get("text", "")).strip()[:300]

            if not message:
                self.reply(400, '{"error":"empty announcement"}')
                return

            with lock:
                announcement = message

            self.reply(200, '{"ok":true}')

        elif self.path == "/admin/maintenance":
            user = self.current_user()

            if user != "DARK":
                self.reply(403, '{"error":"admin only"}')
                return

            enabled = payload.get("enabled") is True

            with lock:
                maintenance = enabled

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
