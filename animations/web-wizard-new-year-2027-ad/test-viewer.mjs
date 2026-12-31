import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {mkdirSync} from 'node:fs'
mkdirSync(new URL('./proof/',import.meta.url),{recursive:true})
const b=await chromium.launch({headless:true,channel:'chrome'})
try{
 const p=await b.newPage({offline:true,viewport:{width:1000,height:870}})
 let errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',e=>{if(e.type()==='error')console.error(e.text().slice(0,120))})
 await p.goto(new URL('./web-wizard-new-year-2027-ad-viewer.html',import.meta.url).href)
 await p.locator('canvas').waitFor({timeout:15000})
 for(let i of [7,9,8,2,0,4]){
 await p.locator('nav button').nth(i).click()
 assert.equal(await p.locator('nav button').nth(i).getAttribute('class'),'on')
 }
 await p.locator('#cap').click();assert.equal(await p.locator('#cap').innerText(),'Captions off')
 await p.locator('#cap').click()
 await p.locator('nav button').nth(8).click()
 await p.locator('#play').click()
 await p.waitForFunction(()=>document.querySelector('audio').currentTime>25.6)
 await p.locator('#play').click()
 await p.screenshot({path:new URL('proof/interactive.png',import.meta.url).pathname.split('%20').join(' ')})
 assert.deepEqual(errors,[]);console.log('Offline play, pause, captions, scene jumps passed',await p.locator('time').innerText())
}finally{await b.close()}
