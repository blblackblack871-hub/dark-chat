import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8000"))

PAGE = r"""
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DARK BREACH</title>

<style>
*{box-sizing:border-box}
body{
 margin:0;background:#050505;color:white;
 font-family:Arial,sans-serif;overflow:hidden;
}
#app{
 min-height:100vh;display:flex;align-items:center;
 justify-content:center;text-align:center;padding:20px;
 background:radial-gradient(circle,#250000,#050505 65%);
}
.screen{display:none;width:100%;max-width:600px}
.screen.active{display:block;animation:enter .8s}
h1{font-size:clamp(35px,8vw,65px);color:#ff2020;
 text-shadow:0 0 15px red,0 0 35px #900}
p{font-size:21px;color:#ddd}
button{
 background:#a00000;color:white;border:1px solid red;
 padding:17px 42px;font-size:20px;border-radius:8px;
 cursor:pointer;box-shadow:0 0 20px #900;
}
button:hover{background:red;transform:scale(1.05)}
.bar{
 width:100%;height:13px;background:#251010;
 border-radius:20px;overflow:hidden;margin:30px 0;
}
.progress{
 height:100%;width:0;background:#ff2020;
 box-shadow:0 0 20px red;transition:width .2s;
}
@keyframes enter{
 from{opacity:0;transform:scale(.92)}
 to{opacity:1;transform:scale(1)}
}
@keyframes flicker{
 0%,100%{opacity:1}
 50%{opacity:.45}
}
@keyframes pulse{
 0%,100%{text-shadow:0 0 10px red}
 50%{text-shadow:0 0 40px red,0 0 70px red}
}
.hacked{animation:flicker .18s infinite}
.hacked h1{animation:pulse 1s infinite}
.small{font-size:13px;color:#777}
</style>
</head>

<body>
<div id="app">

<section id="start" class="screen active">
 <h1>DARK BREACH</h1>
 <p>هل أنت مستعد؟</p>
 <button onclick="start()">اضغط للبدء</button>
</section>

<section id="loading" class="screen">
 <h1>جاري التحميل</h1>
 <p id="status">يرجى الانتظار...</p>
 <div class="bar"><div class="progress" id="progress"></div></div>
 <p id="percent">0%</p>
</section>

<section id="hacked" class="screen hacked">
 <h1>⚠ تم تهكيرك!</h1>
 <p>تم جمع جميع معلوماتك!</p>
 <p id="fakeData"></p>
</section>

</div>

<script>
function show(id){
 document.querySelectorAll(".screen").forEach(x=>{
  x.classList.remove("active");
 });
 document.getElementById(id).classList.add("active");
}

function start(){
 show("loading");
 let progress=0;

 let timer=setInterval(()=>{
  progress+=2;
  document.getElementById("progress").style.width=progress+"%";
  document.getElementById("percent").textContent=progress+"%";

  if(progress>=100){
   clearInterval(timer);
   setTimeout(finish,700);
  }
 },90);
}

function finish(){
 show("hacked");
 document.getElementById("fakeData").textContent=
 "SYSTEM: DARK BREACH";
}
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.encode("utf-8"))

    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
print("DARK BREACH is running")
server.serve_forever()
