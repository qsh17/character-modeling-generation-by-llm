'use strict';
const $=q=>document.querySelector(q);
const icon=name=>'<svg aria-hidden="true"><use href="#'+name+'"/></svg>';
const label=c=>!c.series&&c.id==='01'?'悟空 Wukong':c.name;
const auto=$('#auto'), menu=$('#contents'), viewer=$('#lightbox');
const pickers=[$('#left'),$('#right')], params=new URLSearchParams(location.search);
const selected=pickers.map((p,i)=>{
  const idx=modelOptions.findIndex(m=>m.key===params.get(p.id));
  return idx===-1?i:idx;
});
if(selected[0]===selected[1]){
  const side=params.has('left')?1:0;
  selected[side]=selected[1-side]===0?1:0;
}
let allModels=!params.has('left')&&!params.has('right');
const indices=modelOptions.map((_,i)=>i);
const displayed=()=>allModels?indices:selected;
const finished=indices.filter(i=>catalog.some(c=>c.pair[i]?.status==='成品'));
const isFinished=i=>finished.includes(i);
$('#catalog-count').textContent='原展厅 '+catalog.length+' × '+modelOptions.length+'　/　四模型 '+seriesCases.length+' × '+seriesOptions.length+'　/　机械零件 5 × 4';
$('#finished-count').textContent=finished.length+' 组';
$('#mesh-count').textContent=(modelOptions.length-finished.length)+' 组';
const matrix=$('.matrix'),track=$('#rows'),header=$('.columns');
matrix.style.setProperty('--slots',String(modelOptions.length+1));
const allHeadings=modelOptions.map(({title},i)=>{
  const el=document.createElement('div');el.className='model-name';el.textContent=title;
  el.classList.toggle('finished',isFinished(i));
  header.append(el);return el;
});
const comparison=()=>new URLSearchParams({left:modelOptions[selected[0]].key,right:modelOptions[selected[1]].key});
const route=c=>c.series?'compare.html?series=rig&play=1#'+c.slug:'compare.html?play=1'+(allModels?'':'&'+comparison())+'#'+c.slug;
function panState(){
  const remaining=track.scrollWidth-track.clientWidth;
  $('.pan').hidden=!allModels||remaining<=1;
  $('#earlier').disabled=track.scrollLeft<=1;
  $('#later').disabled=track.scrollLeft>=remaining-1;
  header.scrollLeft=track.scrollLeft;
}
function panBy(n){
  const size=rows[0].querySelector('.cell').getBoundingClientRect().width;
  track.scrollBy({left:size*n,behavior:'smooth'});
}
$('#earlier').onclick=()=>panBy(-1);
$('#later').onclick=()=>panBy(1);
track.addEventListener('scroll',panState,{passive:true});
function resizeCells(enlarge){
  matrix.classList.toggle('large',enlarge);
  $('#enlarge').setAttribute('aria-pressed',String(enlarge));
  $('#enlarge span').textContent=enlarge?'适应窗口':'大图';
  track.scrollLeft=0;panState();
}
$('#enlarge').onclick=()=>{resizeCells(!matrix.classList.contains('large'));schedule()};
function modeState(){
  document.body.classList.toggle('wide',allModels);
  $('#all').setAttribute('aria-pressed',String(allModels));
  $('#two').setAttribute('aria-pressed',String(!allModels));
  $('#enlarge').hidden=!allModels;
  $('.quick').hidden=allModels;
  pickers.forEach(p=>p.parentElement.hidden=allModels);
  allHeadings.forEach(h=>h.hidden=!allModels);
  viewer.classList.toggle('many',allModels);
}
modeState();
function switchMode(value){
  if(allModels===value)return;
  allModels=value;
  modeState();
  resizeCells(false);
  refreshPair();
}
$('#all').onclick=()=>switchMode(true);
$('#two').onclick=()=>switchMode(false);
const figures=catalog.flatMap(c=>c.pair);
const count=figures.filter(m=>m.ok).length;
$('.totals').textContent=catalog.length+' 张原图 · '+count+' 个模型 · '+count+' 段转台 · '+(figures.length-count)+' 项未导出';
const nameOf=(idx)=>modelOptions[idx].title;
function linkTitle(a){return a.getAttribute('href').split('#').pop()}
const auxiliary=Array.from(document.querySelectorAll('.notes a[href^="compare.html"]'));
function updateLinks(){
  $('#launch').href=route(catalog[4]||catalog[0]);
  auxiliary.forEach(a=>{a.href='compare.html'+(allModels?'':'?'+comparison())+'#'+linkTitle(a)});
  pickers.forEach((p,i)=>{
    p.value=modelOptions[selected[i]].key;
    p.title=nameOf(selected[i])+' · 点击切换';
    p.nextElementSibling.textContent=nameOf(selected[i]);
  });
  document.querySelectorAll('#quick button').forEach(b=>b.setAttribute('aria-pressed',String(modelOptions[selected[1]].key===b.dataset.key)));
  setTabs(false);
}
function setTabs(series){
  viewer.classList.toggle('many',!series&&allModels);
  tabs=['参考图',...(series?seriesOptions.map(m=>m.title):displayed().map(nameOf))].map((title,i)=>{
    const item=document.createElement('button');item.type='button';item.textContent=title;
    item.onclick=()=>showDetail(i);return item;
  });
  $('#views').replaceChildren(...tabs);
}
function refreshPair(){
  const wasPlaying=wanted,priorRow=active;
  discard();
  updateLinks();
  catalog.forEach((c,r)=>displayPair(rows[r],c,r));
  const url=new URL(location.href);
  for(const [k,v] of comparison()){
    if(allModels)url.searchParams.delete(k);else url.searchParams.set(k,v);
  }
  panState();
  try{history.replaceState(history.state,'',url)}catch{}
  if(wasPlaying&&priorRow>=0&&visible(priorRow)>.18)start(priorRow);
  schedule();
}
function choose(side,index){
  if(index<0||index===selected[side])return;
  if(selected[1-side]===index)selected[1-side]=selected[side];
  selected[side]=index;
  refreshPair();
}
pickers.forEach((picker,side)=>{
  let group;
  modelOptions.forEach(({key,title},i)=>{
    if(i===0||isFinished(i)!==isFinished(i-1)){
      group=document.createElement('optgroup');
      group.label=isFinished(i)?'带材质成品':'初始网格';
      picker.append(group);
    }
    group.append(new Option(title,key));
    if(!side&&!isFinished(i)){
      const quick=document.createElement('button');
      quick.type='button';quick.dataset.key=key;quick.textContent=title;quick.title='在右栏查看 '+title;
      quick.addEventListener('click',()=>choose(1,i));
      $('#quick').append(quick);
    }
  });
  picker.onchange=()=>choose(side,picker.selectedIndex);
});
$('#reset').onclick=()=>{
  if(selected[0]===0&&selected[1]===1)return;
  selected[0]=0;selected[1]=1;
  refreshPair();
};
function folderLink(dir,file,label){
  if(!fileLocation.link(dir+file))return '<span aria-disabled="true" title="原件上传中" style="color:#6a737d">'+label+'</span>';
  const description='下载 '+file;
  return '<a download href="'+fileLocation.link(dir+file)+'" data-file="'+file+'" title="'+description+'" aria-label="'+description+'">'+icon('folder')+label+'</a>';
}
function thumb(button,row,kind){
  button.setAttribute('aria-haspopup','dialog');
  button.onclick=()=>openDetail(row,kind);
}
function explanation(info){
  return [info.condition,info.status,info.note].filter(Boolean).join(' · ');
}
const allCases=[...catalog,...seriesCases];
const rigGrid=$('#rig-grid'),rigRows=$('#rig-rows'),rigHead=$('#rig-grid .columns');
let rigView='front';
const rigPoster=(c,key)=>rigView==='orbit'?orbitDir(c,key)+'view-0.jpg':assetDir(c)+'视图/'+c.stem+'-'+key+'-'+rigView+'.webp';
for(const option of seriesOptions){
  const el=document.createElement('div');
  el.className='model-name finished';el.textContent=option.title;rigHead.append(el);
}
$('#rig-csv').innerHTML=folderLink(seriesRoot,'measurements.csv','模型测量表');
$('#rig-prompt').innerHTML=folderLink(seriesRoot,'prompt.txt','英文提示词');
$('#rig-menu').onclick=()=>{
  menu.showModal();suspend();$('#menu .division:nth-of-type(2)').scrollIntoView({block:'start'});
};
rigRows.addEventListener('scroll',()=>{rigHead.scrollLeft=rigRows.scrollLeft},{passive:true});
function setRigView(view){
  if(view===rigView)return;
  if(active>=catalog.length)discard();
  rigView=view;blocked=-1;
  rigGrid.classList.toggle('playback',view==='orbit');
  for(const btn of document.querySelectorAll('#series [data-view]'))btn.setAttribute('aria-pressed',String(view===btn.dataset.view));
  seriesCases.forEach((c,i)=>{
    const cards=rows[catalog.length+i].querySelectorAll('.model:has(.result)');
    cards.forEach(card=>{card.querySelector('img').src=rigPoster(c,card.dataset.key)});
  });
  schedule();
}
for(const btn of document.querySelectorAll('#series [data-view]'))btn.onclick=()=>setRigView(btn.dataset.view);
function rigInfo(c,info){
  const el=document.createElement('div');el.className='rig-meta';
  const metric=(text,style='')=>{const span=document.createElement('span');span.className=style;span.textContent=text;el.append(span)};
  if(!info)metric(c.id+'　'+c.name);
  else{
    metric((info.triangles/10000).toFixed(2)+' 万面');metric('·');metric(info.bones+' 关节');metric('·');
    metric(info.late?'超 0.42 秒*':(c.id==='01'||info.historic?'墙钟 ':'')+(info.seconds/60).toFixed(1)+' 分钟',info.late?'late':'');
    el.title=info.triangles.toLocaleString('zh-CN')+' 三角面 · '+info.seconds+' 秒 · '+info.note;
  }
  return el;
}
function addDivision(text){
  const title=document.createElement('strong');title.className='division';title.textContent=text;$('#menu').append(title);
}


$('#rig-sheets').innerHTML=['正面','斜侧','背面'].map(face=>folderLink(seriesRoot+'对比图/',face+'.png',face+'长图')).join('　');

function displayPair(row,c,index){
  const options=c.series?seriesOptions:modelOptions;
  const visibleIds=c.series?seriesOptions.map((_,i)=>i):displayed();
  row.querySelector('.open').href=route(c);
  row.querySelectorAll('.model').forEach(el=>el.remove());
  let available=0;
  visibleIds.forEach((which,side)=>{
    const container=document.createElement('div');
    container.className='cell model';container.dataset.key=options[which].key;row.append(container);
    const {key,title}=options[which],info=c.pair[which];
    const file=(c.stem||c.slug)+'-'+key,dir=assetDir(c);
    const still=c.series?rigPoster(c,key):'cases/'+c.slug+'/'+key+'/view-0.jpg';
    const why=explanation(info);
    container.classList.toggle('initial',!c.series&&!isFinished(which));
    if(!info.ok){
      container.innerHTML='<button type="button" class="stage unavailable"><strong>未导出网格</strong><small></small></button><div class="mediafiles"><button type="button" class="reason">查看失败原因</button></div>';
      container.querySelector('.stage').title=title+' · '+why;
      if(c.series){
        container.classList.add('missing');
        container.querySelector('strong').textContent=info.status;
        container.querySelector('small').textContent=title;
        container.querySelector('.reason').textContent='查看说明';
        const bar=document.createElement('div');bar.className='rig-meta';bar.textContent='未计入统计';
        container.querySelector('.mediafiles').before(bar);
      }else container.querySelector('small').textContent=info.condition+' · '+info.status;
      thumb(container.querySelector('.reason'),index,side+1);
    }else{
      ++available;
      container.innerHTML='<button type="button" class="stage result" data-source="'+fileLocation.preview(dir+file+'.mp4')+'">'+
        '<img loading="lazy" decoding="async" src="'+still+'"><span class="badge">'+icon('expand')+'</span></button>'+
        '<div class="mediafiles">'+folderLink(dir,file+'.glb','GLB')+folderLink(dir,file+'.mp4','MP4')+'</div>';
      if(c.series){
        const files=container.querySelector('.mediafiles');
        files.insertAdjacentHTML('beforeend',folderLink(dir,file+'.blend','BLEND'));
        files.before(rigInfo(c,info));
      }
      const button=container.querySelector('.stage');
      button.title='放大 '+c.name+' · '+title+(!c.series&&!isFinished(which)?'　'+why:'');
      button.querySelector('img').alt=c.name+' · '+title;
      if(!c.series&&!isFinished(which)){
        const note=document.createElement('span');
        note.className='flag'+(info.status==='形体失败'?' failed':'');
        note.title=why;
        note.textContent=info.condition+(info.status==='形体失败'?' · 形体失败':'');
        container.querySelector('.mediafiles').prepend(note);
      }
    }
    thumb(container.querySelector('button'),index,side+1);
  });
  const toggle=row.querySelector('.switch');
  toggle.disabled=available===0;
  toggle.dataset.label=available>1?'同步播放':'播放转台';
  toggle.innerHTML=icon('play')+toggle.dataset.label;
}
addDivision('作品索引 · 13 件');
const rows=allCases.map((c,index)=>{
  if(index===catalog.length)addDivision('四模型对照 · 6 件');
  const slug=c.slug,dir=assetDir(c);
  const still=c.series?dir+'reference.webp':'cases/'+slug+'/reference.webp';
  const mini=c.series?still:'web/'+slug+'.webp';
  const row=document.createElement('section');
  row.className='study';row.id=slug;row.setAttribute('aria-label',c.id+' '+label(c));
  row.innerHTML='<div class="identity"><small>'+c.id+'</small><h3>'+label(c)+'</h3><a class="open" href="'+route(c)+'">进入展厅 '+icon('go')+'</a>'+
    '<button type="button" class="switch" aria-pressed="false">'+icon('play')+'同步播放</button></div>'+
    '<div class="cell"><button type="button" class="stage ref '+(!c.series&&['01','02','13'].includes(c.id)?'opaque':'')+'" title="放大参考图">'+
    '<img loading="lazy" decoding="async" alt="'+c.name+' 参考图" src="'+still+'"><span class="badge">'+icon('expand')+'</span></button>'+
    '<div class="mediafiles">'+folderLink(dir,'reference.png','PNG')+'</div></div>';
  if(c.series)row.querySelector('.mediafiles').before(rigInfo(c));
  (c.series?rigRows:track).append(row);
  const a=document.createElement('a');a.href='#'+(c.series?'':'row-')+slug;
  a.innerHTML='<small>'+c.id+'</small><img loading="lazy" alt="" src="'+mini+'">'+label(c);
  a.onclick=()=>menu.close();$('#menu').append(a);
  thumb(row.querySelector('.ref'),index,0);
  displayPair(row,c,index);
  row.querySelector('.switch').onclick=()=>{
    if(c.series&&rigView!=='orbit')setRigView('orbit');
    if(active===index&&wanted){blocked=index;wanted=false;suspend()}
    else{blocked=-1;start(index)}
  };
  return row;
});
let active=-1,blocked=-1,pair=[],wanted=false,clock=0,task=0,version=0;
auto.checked=!matchMedia('(prefers-reduced-motion: reduce)').matches&&!navigator.connection?.saveData;
function mark(on){
  if(active<0)return;
  const row=rows[active],btn=row.querySelector('.switch');
  row.classList.toggle('playing',on);
  btn.innerHTML=on?icon('pause')+'暂停播放':icon('play')+btn.dataset.label;
  btn.setAttribute('aria-pressed',String(on));
}
function suspend(){
  ++version;cancelAnimationFrame(clock);
  pair.forEach(v=>v.pause());mark(false);
}
function discard(){
  suspend();
  if(active>=0)rows[active].classList.remove('moving');
  for(const v of pair){v.remove();v.removeAttribute('src');v.load()}
  pair=[];active=-1;wanted=false;
}
function disabled(){return document.hidden||viewer.open||menu.open||$('#part-view')?.open}
function start(index){
  if(index<0||disabled()||!rows[index].querySelector('.result'))return;
  if(active!==index){
    discard();
    active=index;
    pair=Array.from(rows[index].querySelectorAll('.result'),el=>{
      const video=document.createElement('video');
      video.muted=true;video.playsInline=true;video.preload='auto';
      video.setAttribute('aria-hidden','true');video.src=el.dataset.source;
      el.querySelector('img').after(video);
      return video;
    });
  }
  if(wanted&&rows[index].classList.contains('playing'))return;
  wanted=true;mark(true);
  const token=++version;
  function fail(){
    if(token!==version)return;
    blocked=index;discard();
  }
  function resume(){
    if(token!==version)return;
    if(pair.some(v=>v.error)){fail();return}
    if(pair.some(v=>v.readyState<2||v.seeking)){clock=requestAnimationFrame(resume);return}
    Promise.all(pair.map(v=>v.play())).then(()=>{
      if(token!==version)return;
      rows[index].classList.add('moving');clock=requestAnimationFrame(sync);
    }).catch(fail);
  }
  function sync(){
    if(token!==version)return;
    if(pair.some(v=>v.error)){fail();return}
    const positions=pair.map(v=>v.currentTime),end=pair.some(v=>v.ended);
    if(end||Math.max(...positions)-Math.min(...positions)>.10){
      const t=end?0:Math.min(...positions);
      pair.forEach(v=>{v.pause();v.currentTime=t});
      clock=requestAnimationFrame(resume);
    }else clock=requestAnimationFrame(sync);
  }
  resume();
}
function visible(i){
  const r=rows[i].querySelector('.ref').getBoundingClientRect();
  return Math.max(0,Math.min(innerHeight,r.bottom)-Math.max(r.top,header.offsetHeight+$('.pan').offsetHeight))/Math.max(1,r.height);
}
function follow(){
  if(disabled())return;
  if(blocked>=0&&visible(blocked)<.25)blocked=-1;
  if(active>=0&&visible(active)<.18)discard();
  if(!auto.checked){
    if(active>=0&&wanted)start(active);
    return;
  }
  const n=rows.findIndex((row,i)=>(!allCases[i].series||rigView==='orbit')&&visible(i)>=.64);
  if(n>=0&&blocked!==n)start(n);
}
function schedule(){
  clearTimeout(task);task=setTimeout(follow,95);
}
auto.onchange=()=>{
  blocked=-1;
  if(auto.checked)follow();
  else{wanted=false;suspend()}
};
let detailRow=-1,detailKind=0,angle=0,animate=false;
let tabs=[];
function clearDetail(){
  const old=$('#detail video');
  if(old){
    if(old.readyState>=2&&Number.isFinite(old.currentTime))angle=old.currentTime;
    animate=!old.paused;
    old.pause();old.removeAttribute('src');old.load();
  }
  $('#detail').replaceChildren();
}
function showDetail(kind){
  clearDetail();
  detailKind=(kind+tabs.length)%tabs.length;
  const c=allCases[detailRow],dir=assetDir(c),still=c.series&&rigView!=='orbit';
  viewer.classList.toggle('studio',!!still&&(detailKind===0||c.pair[detailKind-1].ok));
  const where=$('#locate'),box=$('#detail');
  const chosen=c.series?detailKind-1:displayed()[detailKind-1];
  const name=detailKind===0?'参考图':c.series?seriesOptions[chosen].title:nameOf(chosen);
  const info=c.pair[chosen],observation=$('#observation');
  observation.hidden=c.series||!(info?.ok&&!isFinished(chosen));
  observation.textContent=observation.hidden?'':explanation(info);
  if(info&&!info.ok&&document.activeElement===where)$('#lightbox .dismiss').focus({preventScroll:true});
  where.hidden=!!info&&!info.ok;
  const key=(c.series?seriesOptions:modelOptions)[chosen]?.key;
  const file=detailKind===0?'reference.png':still?'视图/'+c.stem+'-'+key+'-'+rigView+'.png':(c.stem||c.slug)+'-'+key+'.mp4';
  if(!where.hidden)fileLocation.connect(where,dir,file);
  else{
    where.removeAttribute('href');where.removeAttribute('data-file');
    where.removeAttribute('title');where.removeAttribute('aria-label');
  }
  $('#caption').textContent=c.id+'　'+label(c)+'　/　'+name;
  tabs.forEach((btn,i)=>btn.setAttribute('aria-pressed',String(i===detailKind)));
  requestAnimationFrame(()=>{
    if(!viewer.open)return;
    const list=$('#views'),btn=tabs[detailKind];
    list.scrollLeft=btn.offsetLeft-(list.clientWidth-btn.offsetWidth)/2;
  });
  if(detailKind===0||still&&info?.ok){
    const img=new Image();img.alt=label(c)+' '+name;img.src=dir+file;
    box.append(img);
  }else if(!info.ok){
    const reason=document.createElement('div');
    reason.className='empty-result';
    const heading=document.createElement('strong'),text=document.createElement('p');
    heading.textContent=c.series?info.status:'未导出网格';
    text.textContent=c.series?info.note:explanation(info);
    reason.append(heading,text);box.append(reason);
  }else{
    const v=document.createElement('video');
    v.muted=true;v.loop=true;v.playsInline=true;v.preload='auto';v.controls=true;
    v.setAttribute('controlslist','nodownload');
    v.setAttribute('aria-label',label(c)+' '+name+' 转台');
    v.poster=rows[detailRow].querySelectorAll('.model')[detailKind-1].querySelector('img').src;
    const t=angle;
    v.addEventListener('loadedmetadata',()=>{
      if(v.isConnected&&t>0)v.currentTime=Math.min(t,v.duration-.01);
    },{once:true});
    v.src=fileLocation.preview(dir+file);box.append(v);
    if(animate)v.play().catch(()=>{});
  }
}
function openDetail(index,kind){
  detailRow=index;setTabs(!!allCases[index].series);
  angle=active===index&&pair.length?pair[0].currentTime:0;
  animate=active===index?wanted:auto.checked;
  suspend();showDetail(kind);viewer.showModal();
}

$('#prior').onclick=()=>showDetail(detailKind-1);
$('#after').onclick=()=>showDetail(detailKind+1);
for(const dlg of [viewer,menu]){
  dlg.querySelector('.dialogbar button').onclick=()=>dlg.close();
  dlg.addEventListener('close',()=>{
    if(dlg===viewer){
      clearDetail();
      if(active===detailRow)pair.forEach(v=>{
        if(v.readyState>=1&&Math.abs(v.currentTime-angle)>.02)v.currentTime=Math.min(angle,v.duration-.01);
      });
      detailRow=-1;
    }
    schedule();
  });
  dlg.onclick=e=>{if(e.target===dlg)dlg.close()};
}
document.addEventListener('keydown',e=>{
  if(!viewer.open||e.altKey||e.ctrlKey||e.metaKey||e.target.tagName==='VIDEO')return;
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault();showDetail(detailKind+(e.key==='ArrowLeft'?-1:1));
  }
});
$('#jump').onclick=$('.jump-again').onclick=()=>{menu.showModal();suspend()};
document.addEventListener('visibilitychange',()=>{if(document.hidden)suspend();else schedule()});
window.addEventListener('pagehide',discard);
window.addEventListener('pageshow',schedule);
window.addEventListener('scroll',schedule,{passive:true});
window.addEventListener('resize',()=>{panState();schedule()});
document.addEventListener('keydown',e=>{
  if(e.code!=='Space'||e.altKey||e.metaKey||e.ctrlKey||disabled()||e.target.matches('button,a,input,summary,select'))return;
  if(active>=0&&visible(active)>.45){e.preventDefault();rows[active].querySelector('.switch').click()}
});
updateLinks();
panState();
function scrollToRow(){
  const target=document.getElementById(location.hash.slice(1).replace(/^row-/,''));
  if(target)requestAnimationFrame(()=>target.scrollIntoView());
}
if(location.hash)scrollToRow();
window.addEventListener('hashchange',()=>{if(location.hash.startsWith('#row-'))scrollToRow()});
schedule();

