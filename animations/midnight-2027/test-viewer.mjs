import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import path from 'node:path'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',headless:true,timeout:120000})
try{
 const p=await browser.newPage();p.setDefaultTimeout(90000)
 await p.goto(pathToFileURL(path.resolve('Watch.html')).href)
 for(let [width,height] of [[1320,940],[390,844]]){
 await p.setViewportSize({width,height})
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&document.querySelector('img').naturalWidth===1080))
 }
 await p.evaluate(async()=>{let v=document.querySelector('video');v.muted=true;await v.play()})
 await p.waitForFunction(()=>document.querySelector('video').currentTime>.1)
 let state=await p.evaluate(()=>{let v=document.querySelector('video');v.pause();return [v.videoWidth,v.videoHeight,v.duration]})
 console.log('Playback',state)
 assert(state[0]===1080&&state[1]===1920&&Math.abs(state[2]-32)<.04)
}finally{await browser.close()}
