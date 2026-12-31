import {frame} from './film.js'
import fs from 'node:fs'
import {once} from 'node:events'
fs.mkdirSync('proof',{recursive:true})
if(process.argv.length>2){for(let t of process.argv.slice(2))fs.writeFileSync('proof/'+t+'.jpg',frame(+t))}
else for(let i=0;i<750;i++){if(i%75===0)console.error(i);if(!process.stdout.write(frame(i/30)))await once(process.stdout,'drain')}
