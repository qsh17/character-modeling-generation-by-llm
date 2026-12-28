'use strict';
const byId=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const assets='https://github.com/qsh17/character-modeling-generation-by-llm/releases';
const variants=['gpt-6.3','deepseek-1214'];
const videos=[byId('v1'),byId('v2')], pictures=all('.freeze');
const seek=byId('time'), dialog=byId('zoom');
let index=4, seconds=0, playing=false, speed=1, still=false, epoch=0, loop=0, resumeAfterDrag=false;
const pad=n=>String(n).padStart(2,'0');
const current=()=>catalog[index];
const path=()=> 'cases/'+current().slug+'/';
function updatePlay(){
  byId('glyph').setAttribute('href',playing?'#pause':'#play');
  byId('playPause').setAttribute('aria-label',playing?'暂停':'同步播放');
  byId('playPause').setAttribute('aria-pressed',String(playing));
}
function draw(t){
  seconds=Math.max(0,Math.min(t,10));
  seek.value=seconds;
  seek.style.setProperty('--p',seconds*10+'%');
  byId('timer').textContent=seconds.toFixed(1).padStart(4,'0');
  seek.setAttribute('aria-valuetext',seconds.toFixed(1)+' 秒');
}
function align(t){
  draw(t);
  for(const v of videos){
    const pos=Math.min(seconds,9.99);
    if(v.readyState===0&&pos>0)v.preload='auto';
    if(v.readyState>=1&&Math.abs(v.currentTime-pos)>.01)v.currentTime=pos;
  }
}
function pause(){
  const active=playing;
  epoch++;playing=false;
  cancelAnimationFrame(loop);
  videos.forEach(v=>v.pause());
  if(active){align(seconds);notice()}
  updatePlay();
}
function notice(text='',loading=false){
  const status=byId('notice');
  if(status.textContent===text)return;
  status.textContent=text;
  status.hidden=!text;
  status.classList.toggle('buffering',loading);
  byId('playPause').setAttribute('aria-busy',String(loading));
}
function buffered(v,t){
  for(let i=0;i<v.buffered.length;i++){
    if(v.buffered.start(i)<=t+.04&&v.buffered.end(i)>=t)return v.buffered.end(i)-t;
  }
  return 0;
}
function unavailable(token,error){
  if(token!==epoch)return;
  if(error?.name==='NotAllowedError'){
    pause();notice('浏览器已阻止自动播放。点击播放键即可开始。');return;
  }
  pause();setStill(true);notice('浏览器暂时无法同步播放，已切换至定帧。可用 MP4 链接查看原片。');
}
function prepare(){
  const token=++epoch, start=performance.now();
  videos.forEach(v=>{v.pause();v.muted=true;v.preload='auto';v.playbackRate=speed});
  align(seconds);
  function ready(){
    if(!playing||token!==epoch)return;
    if(videos.some(v=>v.error))return unavailable(token);
    const wait=performance.now()-start;
    if(wait>550)notice('正在缓冲两段转台视频…',true);
    const need=Math.min(speed*1.25,Math.max(0,9.95-seconds));
    const both=videos.every(v=>v.readyState>=3&&!v.seeking&&
      (buffered(v,seconds)>=need||v.readyState===4||wait>4000));
    if(!both&&wait<5000){loop=requestAnimationFrame(ready);return}
    align(seconds);notice();
    Promise.all(videos.map(v=>v.play())).catch(error=>unavailable(token,error));
    loop=requestAnimationFrame(tick);
  }
  ready();
}
function tick(){
  if(!playing)return;
  const [a,b]=videos;
  if(a.ended||b.ended){draw(0);prepare();return}
  const gap=Math.abs(a.currentTime-b.currentTime);
  if(gap>.08||(gap>.035&&videos.some(v=>v.readyState<3&&!v.seeking))){
    draw(Math.min(a.currentTime,b.currentTime));prepare();return;
  }
  if(a.readyState>=3&&b.readyState>=3)draw(Math.min(a.currentTime,b.currentTime));
  loop=requestAnimationFrame(tick);
}
function play(){
  if(still)setStill(false);
  if(playing)return;
  if(seconds>=9.98)align(0);
  playing=true;updatePlay();notice();prepare();
}

function toggle(){if(playing)pause();else play()}
let frameRequest=0;
function freeze(t){
  const frame=++frameRequest;
  const n=Math.max(0,Math.min(3,Math.round(t/2.5)));
  const next=variants.map(variant=>path()+variant+'/view-'+n+'.jpg');
  byId('stage').classList.add('pending');
  const timer=setTimeout(()=>{if(still&&frame===frameRequest)notice('正在加载这一组定帧…',true)},400);
  Promise.all(pictures.map((img,k)=>{
    img.src=next[k];return img.decode();
  })).then(()=>{
    if(frame===frameRequest&&still){byId('stage').classList.remove('pending');notice()}
  }).catch(()=>{
    if(frame===frameRequest&&still)notice('定帧加载未完成，点击时间点可重试。')
  }).finally(()=>clearTimeout(timer));
  all('[data-sec]').forEach(el=>el.classList.toggle('active',Number(el.dataset.sec)===n*2.5));
  draw(n*2.5);
}
function setStill(active){
  pause();notice();still=active;
  if(!active)byId('stage').classList.remove('pending');
  videos.forEach(v=>v.hidden=active);
  pictures.forEach(p=>p.hidden=!active);
  byId('stills').classList.toggle('selected',active);
  byId('motion').classList.toggle('selected',!active);
  byId('stills').setAttribute('aria-pressed',String(active));
  byId('motion').setAttribute('aria-pressed',String(!active));
  document.querySelector('.samples').hidden=!active;
  byId('rate').disabled=active;
  seek.step=active?'2.5':'0.01';seek.max='10';
  if(active)freeze(seconds);else align(seconds);
}
function routeTab(tab,replace=false){
  const url=tab==='compare'?'#'+current().slug:'#'+tab;
  if(location.hash!==url){if(replace)history.replaceState(null,'',url);else history.pushState(null,'',url)}
}
function showTab(tab,route=true){
  if(tab!=='compare')pause();
  all('[data-tab]').forEach(btn=>{
    const active=btn.dataset.tab===tab;
    btn.classList.toggle('selected',active);btn.setAttribute('aria-current',active?'page':'false');
    byId(btn.dataset.tab).hidden=!active;
  });
  if(route)routeTab(tab);
}
function select(at,route=true){
  const continuePlaying=playing;
  pause();notice();index=(at+catalog.length)%catalog.length;
  const c=current();
  byId('heading').textContent=c.name;
  document.title=c.name+' · Character Studies';
  byId('number').textContent=c.id;
  byId('png').href=path()+'reference.png';
  const reference=byId('reference'), detail=new Image();
  reference.src='web/'+c.slug+'.webp';
  detail.fetchPriority='high';
  detail.src=path()+'reference.webp';
  detail.decode().then(()=>{
    if(current()===c)reference.src=detail.src;
  }).catch(()=>{
    if(current()===c)reference.src=byId('png').href;
  });
  byId('reference').alt=c.name+' 参考图';
  byId('reference').parentElement.classList.toggle('opaque',['01','02','13'].includes(c.id));
  byId('png').download=c.slug+'-reference.png';
  draw(0);
  videos.forEach((v,k)=>{
    let name=c.slug+'-'+variants[k];
    v.poster=path()+variants[k]+'/view-0.jpg';
    v.preload='none';v.src='media/'+name+'.mp4';v.load();v.playbackRate=speed;
    all('[data-glb]')[k].href=assets+'/download/v1.0.0/'+name+'.glb';
    all('[data-mp4]')[k].href=assets+'/download/v1.0.0/'+name+'.mp4';
  });
  if(still)freeze(0);
  const strip=byId('strip'),selected=strip.children[index];
  for(const el of strip.children){
    el.classList.toggle('active',el===selected);el.setAttribute('aria-pressed',String(el===selected));
  }
  if(strip.scrollWidth>strip.clientWidth)strip.scrollLeft=selected.offsetLeft-strip.offsetLeft-strip.clientWidth/2+selected.clientWidth/2;
  byId('indexLabel').textContent=c.id+' / '+pad(catalog.length);
  if(route){showTab('compare',false);routeTab('compare')}
  if(continuePlaying&&!still)play();
}
function route(){
  const key=location.hash.slice(1),idx=catalog.findIndex(c=>c.slug===key);
  const tab=['data','method'].includes(key)?key:'compare';
  showTab(tab,false);
  if(idx>=0&&idx!==index)select(idx,false);
}
let resumeAfterZoom=false;
function large(k){
  resumeAfterZoom=playing;
  pause();const panel=all('.panel')[k], dest=byId('viewer');
  byId('zoomtitle').textContent=current().name+'　/　'+panel.querySelector('h2').textContent;
  const src=k===0?byId('reference'):still?pictures[k-1]:videos[k-1];
  const el=src.cloneNode(false);el.removeAttribute('id');el.hidden=false;
  if(k===0)el.src=byId('png').href;
  if(el.tagName==='VIDEO'){
    el.controls=true;el.preload='auto';el.muted=true;el.playsInline=true;el.loop=true;
    el.addEventListener('loadedmetadata',()=>{
      el.currentTime=seconds;
      el.playbackRate=speed;
    },{once:true});
  }
  dest.replaceChildren(el);dialog.showModal();
  if(el.tagName==='VIDEO'&&resumeAfterZoom)el.play().catch(()=>{});
}
byId('total').textContent=pad(catalog.length);
byId('strip').style.setProperty('--columns',catalog.length);
for(let i=0;i<catalog.length;i++){
  const c=catalog[i],btn=document.createElement('button');btn.className='thumb';btn.title=c.name;btn.setAttribute('aria-label',c.id+' '+c.name);
  btn.innerHTML='<img loading="eager" alt="" src="web/'+c.slug+'.webp"><span class="num">'+c.id+'</span>';
  btn.onclick=()=>select(i);byId('strip').append(btn);
  const tr=document.createElement('tr');
  let cells='<td><button>'+c.id+'　'+c.name+'</button></td>';
  for(const key of ['triangles','bones','materials','images']){
    const values=c.pair.map(p=>p[key].toLocaleString('en-US'));
    cells+='<td>'+values[0]+'<i>/</i><span>'+values[1]+'</span></td>';
  }
  tr.innerHTML=cells;tr.querySelector('button').onclick=()=>{select(i);window.scrollTo(0,0)};
  byId('values').append(tr);
}
byId('previous').onclick=()=>select(index-1);
byId('next').onclick=()=>select(index+1);
byId('playPause').onclick=toggle;
byId('restart').onclick=()=>{pause();if(still)freeze(0);else align(0)};
byId('rate').onclick=()=>{
  speed=({1:0.5,0.5:0.25,0.25:2,2:1})[speed];
  videos.forEach(v=>v.playbackRate=speed);byId('rate').textContent=speed+'×';
};
byId('motion').onclick=()=>{if(still)setStill(false);play()};
byId('stills').onclick=()=>setStill(true);
seek.onpointerdown=()=>{resumeAfterDrag=playing;pause()};
seek.oninput=()=>{if(still)freeze(+seek.value);else align(+seek.value)};
seek.onchange=()=>{if(resumeAfterDrag&&!still)play();resumeAfterDrag=false};
seek.onpointercancel=()=>resumeAfterDrag=false;
videos.forEach(v=>{v.addEventListener('loadedmetadata',()=>{if(seconds>0&&!still)v.currentTime=Math.min(seconds,9.99)})});
all('[data-sec]').forEach(b=>b.onclick=()=>freeze(+b.dataset.sec));
all('[data-zoom]').forEach(b=>b.onclick=()=>large(+b.dataset.zoom));
for(const video of videos){
  const panel=video.parentElement;
  panel.title='左右拖动同步转台 · 单击放大';
  let drag=null;
  panel.addEventListener('pointerdown',e=>{
    if(still||!e.isPrimary||e.button!==0)return;
    drag={id:e.pointerId,x:e.clientX,y:e.clientY,active:false};
  });
  panel.addEventListener('pointermove',e=>{
    if(!drag||e.pointerId!==drag.id)return;
    const dx=e.clientX-drag.x;
    if(!drag.active){
      if(Math.abs(dx)<6)return;
      if(Math.abs(e.clientY-drag.y)>Math.abs(dx)){drag=null;return}
      panel.setPointerCapture(e.pointerId);
      drag.active=true;drag.resume=playing;drag.time=seconds;
      panel.classList.add('turning');pause();
    }
    const t=drag.time+dx*10/panel.clientWidth;
    align((t%10+10)%10);
  });
  function finish(e){
    if(!drag||e.pointerId!==drag.id)return;
    const {active,resume}=drag;
    drag=null;
    if(!active)return;
    panel.classList.remove('turning');
    if(resume&&!document.hidden)play();
    if(e.type==='pointerup'){
      const stop=click=>{click.preventDefault();click.stopImmediatePropagation()};
      panel.addEventListener('click',stop,{once:true,capture:true});
      setTimeout(()=>panel.removeEventListener('click',stop,true),0);
    }
  }
  panel.addEventListener('pointerup',finish);
  panel.addEventListener('pointercancel',finish);
  panel.addEventListener('lostpointercapture',e=>{if(e.target===panel)finish(e)});
  panel.addEventListener('pointerleave',()=>{if(!drag?.active)drag=null});
}
all('[data-tab]').forEach(b=>b.onclick=()=>showTab(b.dataset.tab));
all('.release').forEach(a=>a.href=assets+'/tag/v1.0.0');
byId('close').onclick=()=>dialog.close();
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
dialog.onclose=()=>{
  const clip=byId('viewer').querySelector('video');
  if(clip&&clip.readyState>=2){
    resumeAfterZoom=!clip.paused;
    align(clip.currentTime);
    clip.pause();
  }
  byId('viewer').replaceChildren();
  if(resumeAfterZoom&&!document.hidden&&!byId('compare').hidden)play();
  resumeAfterZoom=false;
};
document.addEventListener('keydown',e=>{
 if(dialog.open||byId('compare').hidden||e.ctrlKey||e.altKey||e.metaKey||e.target===seek)return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();select(index+(e.key==='ArrowRight'?1:-1))}
 if(e.code==='Space'&&(!e.target.matches('button,a')||e.target.matches('.thumb,#playPause,[data-tab]'))){e.preventDefault();toggle()}
});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
window.addEventListener('popstate',route);
const initial=catalog.findIndex(c=>c.slug===location.hash.slice(1));
select(initial<0?index:initial,false);route();
const requested=new URLSearchParams(location.search).get('play');
const autoplay=requested==='1'||(requested===null&&!matchMedia('(prefers-reduced-motion: reduce)').matches);
if(autoplay&&!byId('compare').hidden){
  const start=()=>{
    if(document.hidden)return;
    document.removeEventListener('visibilitychange',start);
    if(!byId('compare').hidden&&!dialog.open&&!still)play();
  };
  if(document.hidden)document.addEventListener('visibilitychange',start);
  else start();
}

