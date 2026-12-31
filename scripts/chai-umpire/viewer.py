"""An offline comparison player, with no external requests."""
from pathlib import Path
def create():
 for filename in ['Third-Umpire.mp4','Third-Umpire-International.mp4','Cover.jpg']:
  p=Path(filename)
  if not p.is_file() or p.stat().st_size<1024:raise RuntimeError('Missing '+filename)
 Path('Watch.html').write_text("""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Third Umpire · Screening room</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#091624;color:#fef8df;font:16px system-ui}
main{display:flex;align-items:center;justify-content:center;min-height:100svh;gap:min(6vw,90px);padding:22px}
video{max-height:92vh;width:min(95%,51vh);aspect-ratio:9/16;background:#000;box-shadow:0 14px 56px #010b14}
section{max-width:410px}small{letter-spacing:.23em;color:#ffca60;font-weight:700}
h1{font:italic 900 clamp(46px,7vw,90px)/.91 Impact,sans-serif;letter-spacing:.01em;margin:20px 0}
p{line-height:1.55;color:#b4c4ce}button{font:inherit;color:inherit;border:1px solid #667789;background:transparent;padding:.56em .9em;cursor:pointer}
button[aria-pressed=true]{background:#febb40;color:#121b2a;border-color:#febb40}
nav{margin-top:24px;border-top:1px solid #526074;padding-top:15px}
nav button{width:100%;text-align:left;border:none;color:#dfebeb;padding:.44em .12em}
nav button:hover{color:#febb40}
@media(max-width:760px){main{flex-direction:column}video{max-height:76svh;width:min(90vw,42.75svh)}section{width:100%}h1{font-size:44px}h1 br{display:none}}
</style>
<main><video id="film" preload="metadata" playsinline controls poster="Cover.jpg" src="Third-Umpire.mp4"></video>
<section><small>GULLY CRICKET &nbsp; / &nbsp; 12.5 SEC</small><h1>THIRD <br>UMPIRE</h1>
<p>One ball left. Six runs to win. The tea stall is in the way.</p>
<button aria-pressed="true" id="hindi">Hindi + English subs</button>
<button aria-pressed="false" id="other">No dialogue</button>
<nav>
<button data-f="1">00:00 &nbsp; Last delivery</button>
<button data-f="60">00:02.46 &nbsp; Under the wires</button>
<button data-f="97">00:04 &nbsp; Night Owl Chai</button>
<button data-f="176">00:07.29 &nbsp; The catch</button>
<button data-f="246">00:10.21 &nbsp; The decision</button>
</nav></section></main>
<script>
const film=document.querySelector('#film')
function swap(clean){
 const old=film.currentTime, go=!film.paused
 film.onloadedmetadata=()=>{film.currentTime=old;if(go)film.play()}
 film.src=clean?'Third-Umpire-International.mp4':'Third-Umpire.mp4'
 document.querySelector('#hindi').setAttribute('aria-pressed',!clean)
 document.querySelector('#other').setAttribute('aria-pressed',clean)
}
document.querySelector('#hindi').onclick=()=>swap(false)
document.querySelector('#other').onclick=()=>swap(true)
for(let b of document.querySelectorAll('nav button'))b.onclick=()=>{film.currentTime=(Number(b.dataset.f)-1)/24;film.play()}
</script></html>""")
if __name__=='__main__':create()
