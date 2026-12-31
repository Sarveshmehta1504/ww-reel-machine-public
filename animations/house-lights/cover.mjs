import {chromium} from 'playwright-core'
import {build} from 'esbuild'
import fs from 'node:fs'
const code=(await build({entryPoints:['cover.js'],bundle:true,write:false,format:'iife',loader:{'.png':'dataurl','.woff2':'dataurl'}})).outputFiles[0].text
const browser=await chromium.launch({channel:'chrome',headless:true,timeout:120000})
try{
 let p=await browser.newPage()
 p.setDefaultTimeout(120000)
 await p.addScriptTag({content:code})
 await p.evaluate(()=>window.init(1080))
 for(let i=1;i<4;i++)fs.writeFileSync('Cover-'+i+'.jpg',Buffer.from(await p.evaluate(i=>window.poster(i),i),'base64'))
}finally{await browser.close()}
