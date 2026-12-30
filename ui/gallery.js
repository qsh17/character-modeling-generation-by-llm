'use strict';
const byId=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const rigGallery=new URLSearchParams(location.search).get('series')==='rig';
if(rigGallery){
  document.body.classList.add('rig-gallery');
  catalog.splice(0,catalog.length,...seriesCases);
  modelOptions.splice(0,modelOptions.length,...seriesOptions);
}
function prepareSeries(){
  document.querySelector('.hero .eyebrow').lastChild.textContent=' 四模型对照';
  byId('metricsHint').parentElement.lastChild.textContent='点击角色名回看转台。三角面和关节直接统计自 GLB，未计入导入工具的辅助几何。龙首剑客与 GPT-6.3 标注墙钟用时。其余数字为有效用时。';
  document.querySelector('#method .notes').innerHTML=
    '<h2>01　输入与交付</h2><p>同一行使用同一张原画。前三组均为 max。GPT-6.3 Astra 沿用原展厅的六份作品。01 龙首剑客即原展厅 12 Ivory Tempest，原画 SHA-256 相同。02 火焰守卫为首版，使用 max，01 和 03–06 使用 ultra。</p>'+
    '<h2>02　用时口径</h2><p>龙首剑客和 GPT-6.3 使用历史记录中的整轮墙钟时间。GPT-6.3 的测试没有相同的 45 分钟限制，不能直接对比效率。02–06 的前三组每组有效预算 45 分钟，扣除已记录且实际阻塞工作的排队时间。能够继续工作的重叠等待不扣除，无法核实的等待按零扣除。</p>'+
    '<h2>03　超时记录</h2><p>06 双翼鸟人中，GPT-6.2-Sol 的 GLB 和工程按时提交，视频按整秒起点计为 45 分 00.42 秒。保留这份成片，在数据表中标记超时。</p>'+
    '<h2>04　查看作品</h2><p>总览中的正面、斜侧、背面由 GLB 按统一机位与光照渲染。展厅按时间同步各自的转台预览，机位、灯光和转向可能不同。拖动时间轴可同步定位，点击画面可放大，切换到双组精看可自选两组对照。</p>';
  for(const [id,file,label] of [['data','measurements.csv','模型测量表'],['method','prompt.txt','英文提示词']]){
    const area=document.querySelector('#'+id+' .actions'),link=area.querySelector('a');
    area.replaceChildren(link);link.lastChild.textContent=' '+label;fileLocation.connect(link,seriesRoot,file);
  }
  for(const panel of panels){
    const blend=panel.querySelector('[data-glb]').cloneNode(true);
    blend.removeAttribute('data-glb');blend.dataset.blend='';blend.firstChild.textContent='BLEND ';
    panel.querySelector('.files').append(blend);
  }
  const archive=document.querySelector('footer .collection');
  archive.href='index.html#series';archive.firstChild.textContent='四模型总览 ';archive.title='返回四模型对照';
}


const original=()=>assetDir(current());
const sides=['left','right'],pickers=all('[data-pick]');
const grid=document.querySelector('.panels');
const panels=all('.panel:not(.ref)');
while(panels.length<modelOptions.length){
  const slot=panels[0].cloneNode(true);
  const k=panels.length;
  slot.querySelector('.pick').remove();
  slot.querySelector('video').id='v'+(k+1);
  slot.querySelector('.art').dataset.zoom=k+1;
  slot.querySelector('[data-glb]').dataset.glb=k;
  slot.querySelector('[data-mp4]').dataset.mp4=k;
  panels.push(slot);grid.append(slot);
}
const media=panels.map(el=>el.querySelector('video'));
const stillImages=panels.map(el=>el.querySelector('.freeze'));
for(const panel of panels){
  const name=document.createElement('h2');name.className='modelName';
  panel.querySelector('.caption').prepend(name);
}
let videos=[],pictures=[];
const allIds=modelOptions.map((_,i)=>i);
const finished=i=>rigGallery||catalog.every(c=>c.pair[i].status==='成品');
const completedModels=modelOptions.filter((m,i)=>finished(i));
const meshModels=modelOptions.filter((m,i)=>!finished(i));
byId('inputCount').textContent=catalog.length;
byId('runCount').textContent=modelOptions.length;
byId('meshCount').textContent=meshModels.length;
byId('meshList').textContent=meshModels.map(m=>m.title).join('、');
if(rigGallery)prepareSeries();
for(const button of all('[data-columns="all"]'))button.dataset.columns=allIds.length;
const parallel=()=>chosen.length>2;
const title=k=>modelOptions[chosen[k]].title;
const entry=(k,c=current())=>c.pair[chosen[k]];
const blank=k=>!entry(k).ok;
const variant=k=>modelOptions[chosen[k]].key;
const clips=()=>videos.filter((v,k)=>!blank(k));
function readModels(){
  const query=new URLSearchParams(location.search);
  const ids=sides.map(s=>modelOptions.findIndex(m=>m.key===query.get(s)));
  if(ids.includes(-1))return [...allIds];
  if(ids[0]===ids[1])ids[1]=ids[0]===0?1:0;
  return ids;
}
let chosen=readModels(),lastPair=parallel()?[0,1]:[...chosen];
function modelParams(){
  return new URLSearchParams(sides.map((s,k)=>[s,variant(k)]));
}
function routeModels(){
  const url=new URL(location.href);
  if(parallel())sides.forEach(s=>url.searchParams.delete(s));
  else modelParams().forEach((value,key)=>url.searchParams.set(key,value));
  try{history.replaceState(null,'',url)}catch{}
}
function applyPanelCount(){
  videos=media.slice(0,chosen.length);
  pictures=stillImages.slice(0,chosen.length);
  document.body.classList.toggle('parallel',parallel());
  grid.scrollLeft=0;
  if(!parallel())lastPair=[...chosen];
  for(const button of all('[data-columns]'))button.setAttribute('aria-pressed',String(Number(button.dataset.columns)===chosen.length));
  for(const [k,panel] of panels.entries()){
    panel.hidden=k>=chosen.length;
    if(panel.hidden){
      const v=media[k];v.pause();v.removeAttribute('src');v.removeAttribute('poster');v.load();
      stillImages[k].removeAttribute('src');
      panel.querySelectorAll('.files a').forEach(a=>{
        for(const attr of ['href','data-file','title','aria-label'])a.removeAttribute(attr);
      });
    }
  }
}
function changeDisplay(next){
  if(chosen.join()===next.join())return;
  const resume=playing;
  pause();chosen=next;
  routeModels();applyPanelCount();
  select(index,false,seconds);
  updateData();
  if(resume&&!still)play();
}
function switchModel(k,id){
  if(parallel()||chosen[k]===id)return;
  const next=[...chosen];
  if(next[1-k]===id)next[1-k]=chosen[k];
  next[k]=id;
  changeDisplay(next);
}
for(const button of all('[data-columns]')){
  button.onclick=()=>changeDisplay(Number(button.dataset.columns)>2?[...allIds]:[...lastPair]);
}
for(const picker of pickers){
  for(const [label,items] of [['带材质成品',completedModels],['初始网格',meshModels]]){
    if(!items.length)continue;
    const group=document.createElement('optgroup');
    group.label=label;
    for(const m of items)group.append(new Option(m.title,m.key));
    picker.append(group);
  }
  picker.onchange=()=>switchModel(Number(picker.dataset.pick),modelOptions.findIndex(m=>m.key===picker.value));
}
function timeLabel(c,result){
  if(!result.ok)return result.status;
  if(result.late)return '视频超 0.42 秒';
  return (c.id==='01'||result.historic?'墙钟 ':'')+(result.seconds/60).toFixed(1)+' 分钟';
}
function updateData(){
  const body=byId('values');
  const head=document.querySelector('#data tr');
  head.replaceChildren();
  for(const label of ['角色',...(parallel()?modelOptions.map(m=>m.title):['结果','三角面','骨骼','材质','内嵌图'])]){
    const h=document.createElement('th');h.textContent=label;head.append(h);
  }
  byId('metricsHint').textContent=parallel()?'每格显示运行结果和三角面数，下一行是骨骼、材质、内嵌图数量。':'每列依次显示左侧与右侧模型的数据。';

  if(rigGallery)byId('metricsHint').textContent=parallel()?'每格显示用时、三角面数、关节、材质和内嵌图数。':'每列依次显示左侧与右侧模型的数据。';
  const rows=catalog.map((c,i)=>{
    const tr=document.createElement('tr');
    const button=document.createElement('button');
    button.textContent=c.id+'　'+c.name;
    button.onclick=()=>{select(i);window.scrollTo(0,0)};
    tr.insertCell().append(button);
    if(parallel()){
      c.pair.forEach((result,k)=>{
        const cell=tr.insertCell();
        const status=document.createElement('strong');
        status.textContent=rigGallery?timeLabel(c,result):result.status;
        status.classList.toggle('late',!!result.late);
        status.classList.toggle('failed',result.status.endsWith('失败'));
        cell.title=[title(k),result.condition,result.note].filter(Boolean).join(' · ');
        const count=document.createElement('b'),extra=document.createElement('small');
        count.textContent=result.ok?result.triangles.toLocaleString('en-US')+' 面':'—';
        extra.textContent=result.ok?'骨 '+result.bones+'  材 '+result.materials+'  图 '+result.images:rigGallery?'未计入统计':'未导出网格';
        cell.append(status,count,extra);
      });
      return tr;
    }

    for(const key of ['status','triangles','bones','materials','images']){
      const cell=tr.insertCell();
      for(let k=0;k<2;k++){
        const result=entry(k,c);
        if(k){
          const divider=document.createElement('i');
          divider.textContent='/';cell.append(divider);
        }
        const value=document.createElement(k?'span':'b');
        value.title=title(k)+(result.note?' · '+result.note:'');
        if(key==='status'){
          value.textContent=rigGallery?timeLabel(c,result):result.status;
          value.classList.toggle('late',!!result.late);
          value.classList.toggle('failed',result.status.endsWith('失败'));
        }else value.textContent=result.ok&&result[key]!=null?result[key].toLocaleString('en-US'):'—';
        cell.append(value);
      }
    }
    return tr;
  });
  body.replaceChildren(...rows);
}
function showModel(v,k){
  const c=current(),info=entry(k),key=variant(k),name=(c.stem||c.slug)+'-'+key;
  const art=v.parentElement,panel=art.closest('.panel');
  const empty=art.querySelector('.empty'),badge=panel.querySelector('.verdict');
  const hidden=!info.ok;
  const fileLinks=panel.querySelector('.files');
  panel.querySelector('.modelName').textContent=title(k);
  const text=[info.condition,info.status].filter(Boolean).join(' · ');
  v.hidden=still||hidden;
  pictures[k].hidden=!still||hidden;
  pictures[k].alt=title(k)+' 转台定帧';
  empty.hidden=!hidden;
  if(rigGallery)empty.querySelector('strong').textContent=info.status;
  empty.querySelector('span').textContent=hidden?info.note||'执行失败':'';
  badge.hidden=rigGallery&&hidden||info.status==='成品'&&!info.late;
  badge.textContent=info.late?'视频超 0.42 秒':text;badge.title=info.note||text;
  badge.classList.toggle('failed',info.status.endsWith('失败'));
  art.disabled=hidden;
  art.setAttribute('aria-label',title(k)+' '+text+' '+(info.note||'')+(hidden?'':' 点击放大'));
  art.title=[info.note,hidden?'':'左右拖动同步转台 · 单击放大'].filter(Boolean).join('\n');
  fileLinks.hidden=hidden;
  pictures[k].removeAttribute('src');
  if(hidden){
    fileLinks.querySelectorAll('a').forEach(a=>{
      for(const attr of ['href','data-file','title','aria-label'])a.removeAttribute(attr);
    });
    v.removeAttribute('src');v.removeAttribute('poster');v.load();
    return;
  }
  v.poster=orbitDir(current(),key)+'view-0.jpg';
  v.preload='auto';v.src=fileLocation.preview(original()+name+'.mp4');v.load();v.playbackRate=speed;
  fileLocation.connect(panel.querySelector('[data-glb]'),original(),name+'.glb');
  fileLocation.connect(panel.querySelector('[data-mp4]'),original(),name+'.mp4');
  if(rigGallery)fileLocation.connect(panel.querySelector('[data-blend]'),original(),name+'.blend');
}

const seek=byId('time'), dialog=byId('zoom');
let index=rigGallery?0:4, seconds=0, playing=false, speed=1, still=false, epoch=0, loop=0, resumeAfterDrag=false;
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
  for(const v of clips()){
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
function unavailable(token,error){
  if(token!==epoch)return;
  if(error?.name==='NotAllowedError'){
    pause();notice('浏览器已阻止自动播放。点击播放键即可开始。');return;
  }
  pause();setStill(true);notice('浏览器暂时无法同步播放，已切换至定帧。可在全部下载中打开 MP4 原片。');
}
function prepare(){
  const token=++epoch, start=performance.now(),active=clips();
  active.forEach(v=>{v.pause();v.muted=true;v.preload='auto';v.playbackRate=speed});
  align(seconds);
  function ready(){
    if(!playing||token!==epoch)return;
    if(active.some(v=>v.error))return unavailable(token);
    const wait=performance.now()-start;
    const both=active.every(v=>v.readyState>=2&&!v.seeking);
    if(!both&&wait<2000){loop=requestAnimationFrame(ready);return}
    align(seconds);notice();
    Promise.all(active.map(v=>v.play())).catch(error=>unavailable(token,error));
    loop=requestAnimationFrame(tick);
  }
  ready();
}
function tick(){
  if(!playing)return;
  const active=clips();
  if(active.some(v=>v.ended)){
    if(touring){
      select(index+1,false);
      routeTab('compare',true);
    }else{draw(0);prepare()}
    return;
  }
  const times=active.map(v=>v.currentTime);
  const lead=Math.max(...times),lag=Math.min(...times);
  if(lead-lag>.1&&active.every(v=>v.readyState>=2&&!v.seeking)){
    const pivot=times.sort((a,b)=>a-b)[Math.floor(times.length/2)];
    for(const clip of active)if(Math.abs(clip.currentTime-pivot)>.05)clip.currentTime=pivot;
    draw(pivot);
  }else draw(lag);
  loop=requestAnimationFrame(tick);
}
function play(){
  if(!clips().length)return;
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
  byId('stage').classList.add('pending');
  const timer=setTimeout(()=>{if(still&&frame===frameRequest)notice('正在加载这一组定帧…',true)},400);
  Promise.all(pictures.map((img,k)=>{
    if(blank(k))return;
    img.src=orbitDir(current(),variant(k))+'view-'+n+'.jpg';return img.decode();
  })).then(()=>{
    if(frame===frameRequest&&still){byId('stage').classList.remove('pending');notice()}
  }).catch(()=>{
    if(frame===frameRequest&&still){byId('stage').classList.remove('pending');notice('定帧加载未完成，点击时间点可重试。')}
  }).finally(()=>clearTimeout(timer));
  all('[data-sec]').forEach(el=>el.classList.toggle('active',Number(el.dataset.sec)===n*2.5));
  draw(n*2.5);
}
function setStill(active){
  pause();notice();still=active;
  byId('tour').disabled=active;
  if(!active)byId('stage').classList.remove('pending');
  videos.forEach((v,k)=>v.hidden=active||blank(k));
  pictures.forEach((p,k)=>p.hidden=!active||blank(k));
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
function select(at,route=true,position=0){
  const continuePlaying=playing;
  pause();notice();index=(at+catalog.length)%catalog.length;
  const c=current();
  byId('heading').textContent=c.name;
  grid.classList.toggle('portrait',c.id==='01');
  document.title=c.name+' · Character Studies';
  byId('number').textContent=c.id;
  byId('overview').href='index.html'+(rigGallery||parallel()?'':'?'+modelParams())+'#'+(rigGallery?c.slug:'row-'+c.slug);
  for(const picker of pickers){
    const k=Number(picker.dataset.pick);
    picker.value=variant(k);picker.title=title(k)+' · 切换模型';
  }
  function folderLink(a,file){fileLocation.connect(a,original(),file)}
  folderLink(byId('png'),'reference.png');
  const reference=byId('reference'), detail=new Image();
  reference.src=rigGallery?original()+'reference.webp':'web/'+c.slug+'.webp';
  detail.fetchPriority='high';
  detail.src=rigGallery?reference.src:path()+'reference.webp';
  detail.decode().then(()=>{
    if(current()===c)reference.src=detail.src;
  }).catch(()=>{
    if(current()===c)reference.src=original()+'reference.png';
  });
  byId('reference').alt=c.name+' 参考图';
  byId('reference').parentElement.classList.toggle('opaque',!rigGallery&&['01','02','13'].includes(c.id));
  draw(position);
  videos.forEach(showModel);
  if(still)freeze(position);else align(position);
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
  const next=readModels();
  if(next.join()!==chosen.join()){
    const resume=playing;pause();chosen=next;applyPanelCount();updateData();select(idx>=0?idx:index,false);
    if(resume&&!still)play();
  }else if(idx>=0&&idx!==index)select(idx,false);
}
let resumeAfterZoom=false;
function large(k){
  if(k&&blank(k-1))return;
  resumeAfterZoom=playing;
  pause();const dest=byId('viewer');
  byId('zoomtitle').textContent=current().name+'　/　'+(k?title(k-1):'参考图');
  const src=k===0?byId('reference'):still?pictures[k-1]:videos[k-1];
  const el=src.cloneNode(false);el.removeAttribute('id');el.hidden=false;
  if(k===0)el.src=original()+'reference.png';
  if(el.tagName==='VIDEO'){
    el.controls=true;el.setAttribute('controlslist','nodownload');el.preload='auto';el.muted=true;el.playsInline=true;el.loop=true;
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
  const thumbPath=c.series?assetDir(c)+'reference.webp':'web/'+c.slug+'.webp';
  btn.innerHTML='<img loading="eager" alt="" src="'+thumbPath+'"><span class="num">'+c.id+'</span>';
  btn.onclick=()=>select(i);byId('strip').append(btn);
}
applyPanelCount();
updateData();
const results=catalog.flatMap(c=>c.pair),delivered=results.filter(m=>m.ok).length;
byId('archiveCount').textContent='在线展厅　·　'+catalog.length+' 张原图　/　'+modelOptions.length+' 组模型　/　'+delivered+' 段转台　/　'+(rigGallery?delivered+' 份工程':(results.length-delivered)+' 项未导出');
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
media.forEach(v=>{v.addEventListener('loadedmetadata',()=>{if(seconds>0&&!still)v.currentTime=Math.min(seconds,9.99)})});
all('[data-sec]').forEach(b=>b.onclick=()=>freeze(+b.dataset.sec));
all('[data-zoom]').forEach(b=>b.onclick=()=>large(+b.dataset.zoom));
for(const video of media){
  const panel=video.parentElement;
  panel.title='左右拖动同步转台 · 单击放大';
  let drag=null;
  panel.addEventListener('pointerdown',e=>{
    if(panel.disabled||still||!e.isPrimary||e.button!==0)return;
    if(parallel()&&e.pointerType==='touch'&&grid.scrollWidth>grid.clientWidth)return;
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
 if(dialog.open||byId('compare').hidden||e.ctrlKey||e.altKey||e.metaKey||e.target===seek||e.target.matches('select'))return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();select(index+(e.key==='ArrowRight'?1:-1))}
 if(e.code==='Space'&&(!e.target.matches('button,a')||e.target.matches('.thumb,#playPause,[data-tab],#tour,#screen'))){e.preventDefault();toggle()}
});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
window.addEventListener('popstate',route);
let touring=false;
const tour=byId('tour'),screenButton=byId('screen');
tour.onclick=()=>{
  if(still)return;
  touring=!touring;
  tour.setAttribute('aria-pressed',String(touring));
  tour.title=touring?'停止自动切换角色（A）':'每圈结束后切换到下一个角色（A）';
  if(touring&&!playing)play();
};
function updateScreen(){
  const expanded=!!document.fullscreenElement;
  const label=expanded?'退出全屏':'全屏展示';
  screenButton.title=label+'（F）';
  screenButton.setAttribute('aria-pressed',String(expanded));
  screenButton.querySelector('span').textContent=label;
  screenButton.querySelector('use').setAttribute('href',expanded?'#shrink':'#expand');
}
screenButton.onclick=async()=>{
  try{
    if(document.fullscreenElement)await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  }catch{screenButton.querySelector('span').textContent='请按 F11 全屏'}
};
document.addEventListener('fullscreenchange',updateScreen);
updateScreen();
document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.metaKey||e.altKey||dialog.open||e.repeat||e.target.matches('select'))return;
  if(e.code==='KeyF'){e.preventDefault();screenButton.click()}
  if(e.code==='KeyA'&&!byId('compare').hidden){e.preventDefault();tour.click()}
});
document.querySelector('[data-home]').onclick=e=>{e.preventDefault();showTab('compare')};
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
