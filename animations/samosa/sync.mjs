import fs from 'node:fs'
import {alignPhrases} from './lib/b-speech-timing.mjs'
const takes=fs.readFileSync('voice.txt','utf8').trim().split('\n')
let spans=takes.map((text,n)=>{
 const words=fs.readFileSync('take'+n+'.jsonl','utf8').trim().split('\n').map(i=>JSON.parse(i)).map(w=>({word:w.text,start:w.offset/1e7,end:(w.offset+w.duration)/1e7}))
 return alignPhrases([{text}],words)[0]
})
console.log('Matched all '+takes.length+' scripted takes against '+spans.reduce((a,s)=>a+1+s.last,0)+' word marks.')
