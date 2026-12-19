import * as T from 'three';
export function meshData(raw,fragment){
 const b=raw.buffer, nv=new Uint32Array(b,0,2)[0], nf=new Uint32Array(b,0,2)[1]
 const g=new T.BufferGeometry()
 const pos=new Float32Array(b,8,nv*3), norm=new Float32Array(b,8+nv*12,nv*3),ao=new Float32Array(b,8+nv*24,nv)
 if(fragment){
  const d=fragment.buffer, n=new Uint32Array(d)[0], map=new Uint32Array(d,4,n)
  for(let [attr,source,dim] of [['position',pos,3],['normal',norm,3],['lightAO',ao,1]]){
    let arr=new Float32Array(n*dim)
    for(let i=0;i<n;i++)for(let j=0;j<dim;j++)arr[i*dim+j]=source[map[i]*dim+j]
    g.setAttribute(attr,new T.BufferAttribute(arr,dim))
  }
  g.setAttribute('centerF',new T.BufferAttribute(new Float32Array(d,4+n*4,n*3),3))
  g.setIndex(new T.BufferAttribute(new Uint32Array(d,4+n*16),1))
 }else{
  g.setAttribute('position',new T.BufferAttribute(pos,3))
  g.setAttribute('normal',new T.BufferAttribute(norm,3))
  g.setAttribute('lightAO',new T.BufferAttribute(ao,1))
  g.setIndex(new T.BufferAttribute(new Uint32Array(b,8+nv*28,nf*3),1))
 }
 return g
}
