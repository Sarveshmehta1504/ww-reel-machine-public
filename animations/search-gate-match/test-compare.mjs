import {chromium} from 'playwright-core'
const b=await chromium.launch({channel:'chrome',headless:true})
try{
 const p=await b.newPage({viewport:{width:1280,height:880}})
 await p.goto(new URL('./review/index.html',import.meta.url).href)
 for(let n=0;n<3;n++){
  await p.locator('nav button').nth(n).click()
  await p.waitForFunction(n=>document.querySelector('video').currentSrc.endsWith((n+1)+'.mp4')&&document.querySelector('video').readyState>=2,n)
  for(let j=0;j<10;j++){
   await p.locator('#samples button').nth(j).click()
   await p.waitForFunction(j=>{let v=document.querySelector('video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-v.duration*[.004,.04,.12,.24,.38,.53,.67,.78,.89,.966][j])<.02&&document.querySelector('canvas').width>100},j)
   if(j===[2,5,5][n])await p.screenshot({path:'proof/review'+n+'.jpg',quality:85})
  }
  await p.locator('#play').click()
  await p.waitForFunction(()=>!document.querySelector('video').paused)
  console.log('Played',n+1,'and checked 10 positions')
 }
}finally{await b.close()}
