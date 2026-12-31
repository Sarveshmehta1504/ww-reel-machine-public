const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const html=fs.readFileSync('Sun-Relay.html','utf8')
const make=()=>({children:[],style:{},append(b){this.children.push(b)},setAttribute(){},classList:{toggle(){}}})
const elements={video:{currentTime:0},'#shots':make(),'#timeline':make(),'#title':{},output:{}}
const document={querySelector:id=>elements[id],createElement:make}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document})
const cuts=require('./cuts.json')
const boards=JSON.parse(fs.readFileSync('boards/Sun-Relay.storyboarder')).boards
assert.equal(elements['#shots'].children.length,18)
let length=0
for(let i=0;i<18;i++){
  for(const id of ['#shots','#timeline']){
    elements[id].children[i].onclick()
    assert.equal(elements.video.currentTime,cuts[i][0])
    assert.equal(elements['#title'].textContent,cuts[i][2])
  }
  assert.equal(boards[i].time,length)
  length+=boards[i].duration
  assert.ok(fs.statSync('boards/images/'+boards[i].layers.reference.url).size>100)
  assert.ok(fs.statSync('thumbs/'+i+'.jpg').size>100)
}
assert.equal(length,45000)
for(const file of ['Sun-Relay.mp4','shots.jpg','exposures.csv','mix.wav'])assert.ok(fs.statSync(file).size>100)
console.log('Verified board times, assets and 36 seek targets')
