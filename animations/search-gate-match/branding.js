import artwork from './brand/web-wizard.png'
const mark=new Image()
mark.src=artwork
export async function logoReady(){
 await mark.decode()
 if(mark.naturalWidth!==1080||mark.naturalHeight!==1080)throw Error('Expected the original 1080 px Web Wizard logo')
}
// Only omit the surrounding transparent area. Retain the full wordmark and TM.
export function logo(c,x,y,width){
 const h=width*252/1000
 c.save()
 c.imageSmoothingQuality='high'
 c.drawImage(mark,42,420,1000,252,x-width/2,y-h/2,width,h)
 c.restore()
}
export function signature(c,wide,final){
 const [x,y,w,h,b]=wide?[1648,110,332,102,278]:final?[540,1624,556,158,484]:[540,1608,388,116,326]
 c.save()
 c.beginPath();c.roundRect(x-w/2,y-h/2,w,h,wide?23:32)
 c.fillStyle=wide?'rgba(16,12,17,.91)':'#170e1c';c.fill()
 c.lineWidth=2;c.strokeStyle='rgba(255,239,206,.46)';c.stroke()
 logo(c,x,y,b)
 c.restore()
}
