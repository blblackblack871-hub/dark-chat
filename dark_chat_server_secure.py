
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8000"))

PAGE = r'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DARK BREACH</title>
<style>
*{box-sizing:border-box}
body{
 margin:0;background:#030303;color:white;
 font-family:Arial,sans-serif;overflow:hidden;
}
#app{
 min-height:100vh;display:flex;align-items:center;
 justify-content:center;text-align:center;padding:20px;
 position:relative;overflow:hidden;
 background:radial-gradient(ellipse at center,#300000 0%,#090000 45%,#020202 100%);
}
#particles{position:absolute;inset:0;pointer-events:none}
.particle{
 position:absolute;width:3px;height:3px;background:#ff2020;
 border-radius:50%;box-shadow:0 0 12px red;
 animation:float linear infinite;
}
@keyframes float{
 from{transform:translateY(110vh) scale(.5);opacity:0}
 15%{opacity:1}
 to{transform:translateY(-20vh) scale(1.5);opacity:0}
}
.screen{display:none;width:100%;max-width:650px;position:relative;z-index:2}
.screen.active{display:block;animation:appear .8s ease}
@keyframes appear{
 from{opacity:0;transform:scale(.88) translateY(20px)}
 to{opacity:1;transform:scale(1) translateY(0)}
}
.logo{
 font-size:clamp(40px,10vw,75px);font-weight:900;
 color:#ff2020;letter-spacing:5px;
 text-shadow:0 0 12px red,0 0 35px #b00000;
 animation:glow 2s infinite alternate;
}
@keyframes glow{
 from{text-shadow:0 0 10px red}
 to{text-shadow:0 0 25px red,0 0 65px #ff0000}
}
.subtitle{color:#aaa;font-size:17px;margin:20px 0 35px}
button{
 background:linear-gradient(135deg,#d00000,#610000);
 border:1px solid #ff3030;color:white;
 padding:16px 42px;font-size:19px;border-radius:8px;
 cursor:pointer;box-shadow:0 0 22px #9b0000;
 transition:.25s;
}
button:hover{transform:scale(1.07);box-shadow:0 0 40px red}
.bar{
 height:12px;background:#260909;border-radius:30px;
 overflow:hidden;margin:30px 0;border:1px solid #541111;
}
.progress{
 height:100%;width:0%;
 background:linear-gradient(90deg,#790000,#ff2525);
 box-shadow:0 0 20px red;transition:width .18s;
}
.percent{font-size:30px;color:#ff3333}
.status{color:#bbb;min-height:25px}
.hacked h1{
 color:#ff1515;font-size:clamp(42px,10vw,75px);
 text-shadow:0 0 20px red,0 0 50px #a00000;
}
.hacked p{font-size:22px;color:#eee}
.warning{
 color:#ff3333!important;font-weight:bold;
 animation:blink .45s infinite alternate;
}
@keyframes blink{from{opacity:1}to{opacity:.25}}
.flash{
 position:fixed;inset:0;background:red;z-index:10;
 pointer-events:none;opacity:0;
}
.flash.go{animation:flash .7s}
@keyframes flash{
 0%{opacity:.8}100%{opacity:0}
}
.actions{margin-top:35px}
.small{font-size:12px;color:#777}
</style>
</head>
<body>
<div class="flash" id="flash"></div>
<div id="app">
<div id="particles"></div>

<section id="start" class="screen active">
 <div class="logo">DARK BREACH</div>
 <p class="subtitle">هل أنت مستعد للدخول؟</p>
 <button onclick="start()">اضغط للبدء</button>
</section>

<section id="loading" class="screen">
 <div class="logo">SYSTEM</div>
 <p class="status" id="status">تهيئة النظام...</p>
 <div class="bar"><div class="progress" id="progress"></div></div>
 <div class="percent" id="percent">0%</div>
</section>

<section id="hacked" class="screen hacked">
 <div class="logo">⚠</div>
 <h1 id="title"></h1>
 <p id="message"></p>
 <p class="warning" id="warning"></p>
 <div class="actions">
  <button onclick="restart()">إعادة التجربة</button>
 </div>
</section>
</div>

<script>
const particles=document.getElementById("particles");
for(let i=0;i<35;i++){
 let p=document.createElement("span");
 p.className="particle";
 p.style.left=Math.random()*100+"%";
 p.style.animationDuration=(4+Math.random()*8)+"s";
 p.style.animationDelay=(-Math.random()*10)+"s";
 p.style.opacity=Math.random();
 particles.appendChild(p);
}

function show(id){
 document.querySelectorAll(".screen").forEach(s=>s.classList.remove("active"));
 document.getElementById(id).classList.add("active");
}

function sound(){
 try{
  const audio=new(window.AudioContext||window.webkitAudioContext)();
  const osc=audio.createOscillator();
  const gain=audio.createGain();
  osc.type="sawtooth";
  osc.frequency.setValueAtTime(700,audio.currentTime);
  osc.frequency.exponentialRampToValueAtTime(100,audio.currentTime+.7);
  gain.gain.setValueAtTime(.18,audio.currentTime);
  gain.gain.exponentialRampToValueAtTime(.001,audio.currentTime+.8);
  osc.connect(gain);gain.connect(audio.destination);
  osc.start();osc.stop(audio.currentTime+.8);
 }catch(e){}
}

function start(){
 show("loading");
 let progress=0;
 const statuses=[
  "تهيئة النظام...",
  "فحص تجريبي...",
  "تحميل المؤثرات...",
  "جاري تجهيز المفاجأة...",
  "اكتمل التحميل..."
 ];
 let timer=setInterval(()=>{
  progress+=1;
  document.getElementById("progress").style.width=progress+"%";
  document.getElementById("percent").textContent=progress+"%";
  let index=Math.min(4,Math.floor(progress/20));
  document.getElementById("status").textContent=statuses[index];
  if(progress>=100){
   clearInterval(timer);
   setTimeout(finish,700);
  }
 },55);
}

function typeText(element,text,speed,done){
 let i=0;
 element.textContent="";
 let timer=setInterval(()=>{
  element.textContent+=text[i++];
  if(i>=text.length){
   clearInterval(timer);
   if(done)done();
  }
 },speed);
}

function finish(){
 show("hacked");
 document.getElementById("flash").classList.remove("go");
 void document.getElementById("flash").offsetWidth;
 document.getElementById("flash").classList.add("go");
 sound();
 typeText(document.getElementById("title"),"تم تهكيرك!",100,()=>{
  typeText(document.getElementById("message"),"تم جمع معلوماتك!",65,()=>{
   document.getElementById("warning").textContent="DARK BREACH";
  });
 });
}

function restart(){
 document.getElementById("progress").style.width="0%";
 document.getElementById("percent").textContent="0%";
 document.getElementById("title").textContent="";
 document.getElementById("message").textContent="";
 document.getElementById("warning").textContent="";
 show("start");
}
</script>
</body>
</html>'''

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(PAGE.encode("utf-8"))

    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
print("DARK BREACH 2.0 running")
server.serve_forever()
