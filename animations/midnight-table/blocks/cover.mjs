import {frame} from './film.js'
import {createCanvas,loadImage,GlobalFonts} from '@napi-rs/canvas'
import fs from 'node:fs'
const pic=await loadImage(frame(17.63)),a=createCanvas(1080,1920),c=a.getContext('2d')
c.drawImage(pic,0,0)
const grad=c.createLinearGradient(0,1140,0,1260);grad.addColorStop(0,'#100e2800');grad.addColorStop(1,'#100e28')
c.fillStyle=grad;c.fillRect(0,1140,1080,780)
c.textAlign='center'
function title(t,y,f,col){c.font=f+'px Heavy';c.fillStyle=col;c.fillText(t,533,y,890)}
title('PAPA, MERI BOOKING',1329,82,'#fff8e6')
title('CANCEL?',1486,155,'#ffce62')
title('WEB WIZARD',1610,48,'#64ffcb')
fs.writeFileSync('WebWizard-Cover.jpg',a.toBuffer('image/jpeg',96))
