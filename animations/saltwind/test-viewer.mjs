import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {mkdirSync} from 'node:fs'
mkdirSync(new URL('./proof/',import.meta.url),{recursive:true})
const b=await chromium.launch({headless:true,channel:'chrome'})
try{
 const p=await b.newPage({offline:true,viewport:{width:1000,height:870}})
 let errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',e=>{if(e.type()==='error')errors.push(e.text().slice(0,200))})
 await p.goto(new URL('./saltwind-viewer.html',import.meta.url).href)
 await p.locator('canvas').waitFor({timeout:15000})
 for(let i of [2,1,0]){
 await p.locator('nav button').nth(i).click()
 assert.equal(await p.locator('nav button').nth(i).getAttribute('class'),'on')
 }
 await p.locator('#cap').click();assert.equal(await p.locator('#cap').innerText(),'Dust off')
 await p.locator('#cap').click()
 const frame=await p.locator('canvas').boundingBox(),controls=await p.locator('aside').boundingBox()
 assert(frame.x+frame.width<controls.x && frame.y+frame.height<=870)
 await p.locator('#scrub').focus()
 await p.keyboard.press('Home')
 assert.equal(await p.locator('time').innerText(),'00.0 / 10.0')
 await p.locator('#play').click()
 await p.waitForFunction(()=>document.querySelector('audio').currentTime>.4)
 await p.locator('#play').click()
 assert(await p.locator('audio').evaluate(a=>a.paused && !a.ended))
 await p.locator('nav button').nth(2).click()
 await p.screenshot({path:new URL('proof/interactive.png',import.meta.url).pathname.split('%20').join(' ')})
 assert.deepEqual(errors,[]);console.log('Offline play, pause, dust toggle, scene jumps passed',await p.locator('time').innerText())
}finally{await b.close()}
