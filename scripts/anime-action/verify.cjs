const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const html=fs.readFileSync('Sun-Relay-Action.html','utf8')
const make=()=>({children:[],style:{},append(b){this.children.push(b)},setAttribute(){},classList:{toggle(){}}})
const elements={'#prev':make(),'#next':make(),'#rate':make(),'#loop':make(),'#frame':make(),video:{currentTime:0,playbackRate:1,pause(){this.paused=true}},'#shots':make(),'#timeline':make(),'#title':{},output:{}}
const document={querySelector:id=>elements[id],createElement:make}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document})
const cuts=require('./cuts.json')
const boards=JSON.parse(fs.readFileSync('boards/Action.storyboarder')).boards
assert.equal(elements['#shots'].children.length,24)
let length=0
for(let i=0;i<24;i++){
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
elements['#shots'].children[0].onclick()
elements['#next'].onclick()
assert.equal(elements.video.currentTime,1/24)
elements['#prev'].onclick()
assert.equal(elements.video.currentTime,0)
elements['#rate'].onclick()
assert.equal(elements.video.playbackRate,.5)
elements['#loop'].onclick()
elements['#shots'].children[4].onclick()
assert.equal(elements.video.currentTime,6.25)
for(const file of ['Sun-Relay-Action.mp4','shots.jpg','exposures.csv','mix.wav'])assert.ok(fs.statSync(file).size>100)
console.log('Verified board times, assets and 48 seek targets')
