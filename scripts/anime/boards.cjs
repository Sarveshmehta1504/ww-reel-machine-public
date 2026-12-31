// Uses Wonder Unit's scene and board models, including filename and duration rules.
const fs = require('node:fs')
const model = require('../../tools/creative_stack/Storyboarder/src/js/models/board')
const sceneModel = require('../../tools/creative_stack/Storyboarder/src/js/models/scene')
const cuts = require('./cuts.json')
const scene = {version:'2.1.0', aspectRatio:9/16, fps:24, defaultBoardTiming:2000, boards:[]}
for(let i=0; i<cuts.length; i++){
  const [start, , action] = cuts[i]
  const end = cuts[i+1]?.[0] ?? 45
  const board = model.setup({uid:'SUN'+String(i+1).padStart(2,'0'),time:start*1000,
    duration:(end-start)*1000,action,newShot:true,layers:{reference:{opacity:1}}})
  model.updateUrlsFromIndex(board,i)
  scene.boards.push(board)
}
if(sceneModel.sceneDuration(scene)!==45000) throw Error('Unexpected timing')
fs.mkdirSync('boards/images',{recursive:true})
fs.writeFileSync('boards/Sun-Relay.storyboarder',JSON.stringify(scene,null,2))
console.log('Storyboarder verified',scene.boards.length,'boards,',sceneModel.sceneDuration(scene),'ms')
