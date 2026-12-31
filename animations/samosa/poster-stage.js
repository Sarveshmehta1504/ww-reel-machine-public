const keys=COVER_KEYS
new window.p5(sk=>{
 sk.setup=async()=>{
 sk.noLoop();sk.pixelDensity(1)
 let target=sk.createCanvas(1080,1920);target.parent('poster')
 await window.init(1080)
 window.renderPoster=f=>{
 let {s,flakes}=keys[f]
 t=f/30
 c.setTransform(2,0,0,2,0,0);c.lineJoin=c.lineCap='round'
 bg('#fb5037','#b71d39')
 for(let [x,y,a] of flakes)samosa(x,y,.29,a)
 at(268,284,s,-.065,()=>{big('1 MISSED CALL',0,-31,60,C,434);big('100 SAMOSE',0,42,72,Y,437);big('GAYE!',0,116,82,C)})
 phone(157,592,.49,-.27+.04*sin(15*t),'call')
 samosa(324,567+9*sin(t*6),1.55,.08*sin(t*4),'oops')
 box(135,777,270,59,I,29);txt('@web_wizard.in',270,807,26,C,234,'DM')
 sk.drawingContext.drawImage(canvas,0,0)
 sk.noStroke();sk.fill('#ffefbf')
 for(let [x,y] of [[69,385],[455,424],[407,725],[111,754],[243,150]]){
 let r=22+6*sin(x+6*t);sk.push();sk.translate(x*2,y*2);sk.rotate(.1*sin(4*t+x));sk.beginShape()
 for(let n=0;n<8;n++){let k=n%2?5:r;sk.vertex(k*cos(n*PI/4),1.3*k*sin(n*PI/4))}
 sk.endShape(sk.CLOSE);sk.pop()
 }
 }
 window.renderPoster(0);window.ready=true
 }
})
