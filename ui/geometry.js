'use strict';
const PartGeometry=(()=>{
 const entries=new Map(),promises=new Map();
 const decode=(s,T)=>new T((Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),x=>x.charCodeAt(0))).buffer);
 function add(id,item){entries.set(id,item)}
 function load(id,path){
  if(entries.has(id))return Promise.resolve(entries.get(id));
  if(!promises.has(id))promises.set(id,new Promise((resolve,reject)=>{
   const node=document.createElement('script');
   node.onload=()=>{node.remove();entries.has(id)?resolve(entries.get(id)):reject(Error('数据未就绪'))};
   node.onerror=()=>{promises.delete(id);node.remove();reject(Error('无法读取几何数据'))};
   node.src=path;document.head.append(node);
  }));
  return promises.get(id);
 }
 function fit(part,az,el){
  if(part.frame&&part.frame.az===az&&part.frame.el===el)return part.frame;
  const c=Math.cos(az),s=Math.sin(az),a=Math.cos(el),b=Math.sin(el);
  let l=1e6,r=-1e6,t=1e6,d=-1e6;
  for(const raw of Object.values(part.models)){
   const p=raw.geometry?.p||raw.points||(raw.points=decode(raw.p,Float32Array));
   for(let i=0;i<p.length;i+=3){
    const x=p[i]*c+p[i+1]*s,y=(p[i]*s-p[i+1]*c)*b-p[i+2]*a;
    l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);d=Math.max(d,y);
   }
  }
  return part.frame={az,el,d:Math.max(r-l,d-t),x:(r+l)/2,y:(d+t)/2};
 }
 function pose(item,k){
   const [a,b]=item.pose;
   return [[a,b],[a+Math.PI,.4],[0,Math.PI/2],[0,-Math.PI/2]][k];
 }
 function model(raw){
   if(raw.geometry)return raw.geometry;
   const p=raw.points||decode(raw.p,Float32Array), t=decode(raw.t,Uint32Array);
   const face=new Float32Array(t.length), adj=Array.from({length:p.length/3},()=>[]);
   for(let i=0;i<t.length;i+=3){
     const a=t[i]*3,b=t[i+1]*3,c=t[i+2]*3;
     const x=p[b]-p[a],y=p[b+1]-p[a+1],z=p[b+2]-p[a+2],u=p[c]-p[a],v=p[c+1]-p[a+1],w=p[c+2]-p[a+2];
     const l=y*w-z*v,m=z*u-x*w,n=x*v-y*u,r=Math.hypot(l,m,n)||1;
     face[i]=l/r;face[i+1]=m/r;face[i+2]=n/r;
     for(let j=i;j<i+3;j++)adj[t[j]].push(i);
   }
   const norms=new Float32Array(3*t.length);
   for(let i=0;i<t.length;i++){
     const base=i-i%3;let x=0,y=0,z=0;
     for(const j of adj[t[i]]){
       const cosA=face[base]*face[j]+face[base+1]*face[j+1]+face[base+2]*face[j+2]; if(Math.abs(cosA)>.90){ const sign=cosA<0?-1:1;
         x+=sign*face[j];y+=sign*face[j+1];z+=sign*face[j+2];
       }
     }
     const l=Math.hypot(x,y,z)||1;
     norms[i*3]=x/l;norms[i*3+1]=y/l;norms[i*3+2]=z/l;
   }
   delete raw.p;delete raw.t;return raw.geometry={p,t,norms};
 }
 function draw(canvas,part,version,az,el,zoom,quick=false){
   const obj=model(part.models[version]),p=obj.p,t=obj.t,n=obj.norms;
   const $=canvas.getBoundingClientRect(),aa=quick?Math.min(1,660/$.width):Math.min(2,1570/$.width);
   const w=canvas.width=Math.round($.width*aa),h=canvas.height=Math.round($.height*aa);
   if(!w||!h)return;
   const ctx=canvas.getContext("2d");
   const zbuf=new Float32Array(w*h).fill(-1e6),img=ctx.createImageData(w,h),rgba=img.data;
   const frame=fit(part,az,el);
   const sc=zoom*.885*Math.min(w,h)/frame.d;
   const ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el);
   const loc=new Float32Array(p.length),luma=new Float32Array(t.length),glow=new Float32Array(t.length);
   const center=part.center;
   let minX=1e7,maxX=-1e7,minY=1e7,maxY=-1e7;
   for(let i=0;i<p.length;i+=3){
     const x=p[i]-center[0],y=p[i+1]-center[1],z=p[i+2]-center[2],u=sa*x-ca*y;
     loc[i]=w/2+(x*ca+y*sa)*sc;loc[i+1]=h/2+(u*se-z*ce)*sc;loc[i+2]=(ce*u+z*se)*sc;
     minX=Math.min(minX,loc[i]);maxX=Math.max(maxX,loc[i]);minY=Math.min(minY,loc[i+1]);maxY=Math.max(maxY,loc[i+1]);
   }
   const dx=-frame.x*sc,dy=-frame.y*sc;
   for(let i=0;i<p.length;i+=3){loc[i]+=dx;loc[i+1]+=dy}
   for(let j=0;j<t.length;j++){
     const i=j*3,x=n[i],y=n[i+1],z=n[i+2],u=sa*x-ca*y;
     const zView=u*ce+z*se,side=zView<0?-1:1;const X=(x*ca+y*sa)*side,Y=(z*ce-u*se)*side,Z=zView*side;
     const lam=.48+.40*Math.max(0,-.50*X+.74*Y+.45*Z)+.16*Math.max(0,.85*X+.37*Y+.25*Z)+.13*Y;
     const spec=.26*Math.pow(Math.max(0,-.28*X+.5*Y+.817*Z),26)+.09*Math.pow(Math.max(0,.65*X+.61*Y+.45*Z),15);
     luma[j]=lam;
     glow[j]=spec+.12*Math.pow(Math.max(0,1-Math.abs(Z)),3);
   }
   const color=[116,154,175];
   for(let j=0;j<t.length;j+=3){
     const a=3*t[j],b=3*t[j+1],c=3*t[j+2];
     const ax=loc[a],ay=loc[a+1],az0=loc[a+2],bx=loc[b],by=loc[b+1],cx=loc[c],cy=loc[c+1];
     const x1=bx-ax,y1=by-ay,x2=cx-ax,y2=cy-ay,det=x1*y2-x2*y1;
     if(Math.abs(det)<1e-7)continue;
     const xlo=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),xhi=Math.min(w-1,Math.floor(Math.max(ax,bx,cx)));
     const ylo=Math.max(0,Math.ceil(Math.min(ay,by,cy))),yhi=Math.min(h-1,Math.floor(Math.max(ay,by,cy)));
     const da=y2/det,db=-y1/det,dc=-x2/det,dd=x1/det,za=loc[b+2]-az0,zb=loc[c+2]-az0;
     const ll=luma[j],la=luma[j+1]-ll,lb=luma[j+2]-ll,gl=glow[j],ga=glow[j+1]-gl,gb=glow[j+2]-gl;
     for(let y=ylo;y<=yhi;y++){
       let u=(xlo-ax)*da+(y-ay)*dc,v=(xlo-ax)*db+(y-ay)*dd,k=y*w+xlo;
       for(let x=xlo;x<=xhi;x++,u+=da,v+=db,k++){
         if(u<-.00001||v<-.00001||u+v>1.00001)continue;
         const z=az0+u*za+v*zb;
         if(z<=zbuf[k])continue;
         zbuf[k]=z;
         const brightness=ll+la*u+lb*v,hilite=(gl+ga*u+gb*v)*235;
         const ix=k*4;
         rgba[ix]=color[0]*brightness+hilite;
         rgba[ix+1]=color[1]*brightness+hilite;
         rgba[ix+2]=color[2]*brightness+hilite+5;
         rgba[ix+3]=255;
       }
     }
   }
   if(!quick){
     const shifts=[],rr=[];
     for(let i=0;i<28;i++){
       const r=Math.max(2,sc*(.42+6.7*(i/28)**2)),angle=2.39996*i;
       shifts.push(Math.round(Math.cos(angle)*r)+Math.round(Math.sin(angle)*r)*w);rr.push(r);
     }
     for(let i=0;i<zbuf.length;i++){
       if(zbuf[i]<-1e5)continue;
       let occ=0;
       for(let j=0;j<shifts.length;j++){
         const dz=zbuf[i+shifts[j]]-zbuf[i];
         if(dz>rr[j]*.65&&dz<sc*22)occ+=Math.min(1,(dz/rr[j]-.65)*.9)*(1-dz/(sc*22));
       }
       const factor=1-.033*occ;
       for(let k=0;k<3;k++)rgba[4*i+k]*=factor;
     }
   }
   ctx.putImageData(img,0,0);canvas.dataset.faces=String(t.length/3);
 }
 return {add,load,draw,pose};
})();
