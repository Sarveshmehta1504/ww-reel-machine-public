// Native shot boundaries, then extra accents used when more than 16 files are supplied.
export const fps=60, frames=1186
const cuts=[0,88,160,199,236,311,458,529,607,681,751,829,903,1051,1100,1125]
const extra=[384,978,51,644,718,273,941,495,866,122,569,792,1015,347,421,1162]
export const capacity=cuts.length+extra.length

export function plan(clips){
  const order=cuts.concat(extra.slice(0,Math.max(0,clips.length-cuts.length))).sort((a,b)=>a-b)
  const total=clips.map(()=>0), used=clips.map(()=>0)
  order.forEach((start,i)=>{ total[i%clips.length]+=(order[i+1]??frames)-start })
  return order.map((start,i)=>{
    const index=i%clips.length,clip=clips[index],end=order[i+1]??frames
    // Divide available footage in proportion to the assigned shot lengths.
    // Only overlap passages when the source is shorter than 65% of the slot.
    const speed=Math.min(1,Math.max(.65,clip.duration*fps/total[index]))
    const span=Math.min(clip.duration,(end-start)/fps*speed)
    const center=(used[index]+(end-start)/2)/total[index]*clip.duration
    used[index]+=end-start
    const from=Math.max(0,Math.min(center-span/2,clip.duration-span))
    return {start,end,clip,from,span}
  })
}

// Integrate a positive playback rate. Brake briefly on impact, coast in the
// middle, then race into the next shot. Lens motion continues through holds.
const moments=[14,51,88,122,162,199,236,273,311,347,384,421,458,495,529,569,607,644,681,718,751,792,829,866,903,941,978,996,1015,1051,1069,1100,1125,1162]
const holds=new Set([14,88,162,199,311,458,529,607,644,681,829,903,941,978,1051,1100,1125])
const bell=(x,w)=>Math.exp(-((x/w)**2))
export function playback(start,end){
  let accumulated=0
  const travel=[0]
  for(let frame=start+1;frame<end;frame++){
    const closest=moments.reduce((a,b)=>Math.abs(frame-a)<Math.abs(frame-b)?a:b)
    const d=frame-closest
    const pause=holds.has(closest)&&d>=0&&d<3
    accumulated+=pause?0:.61+1.34*bell(d+3.7,3.4)+.53*bell(d-6,3)+.62*bell(end-frame,4)
    travel.push(accumulated)
  }
  return travel.map(t=>t/accumulated)
}
