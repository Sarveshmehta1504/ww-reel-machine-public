import src from './logo.png'
export const logo=new Image()
logo.src=src
export const ready=logo.decode().then(()=>{if(logo.naturalWidth!==1080||logo.naturalHeight!==1080)throw Error('Check brand master')})
export function mark(c,x,y,w){
 const h=w*270/1020
 c.save()
 c.imageSmoothingQuality='high'
 c.drawImage(logo,30,410,1020,270,x-w/2,y-h/2,w,h)
 c.restore()
}
