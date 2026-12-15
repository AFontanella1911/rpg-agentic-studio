'use strict';
const sheet=document.documentElement.dataset.grid==='true';
const dimensions=()=>sheet?[Number($('poses').value),Number($('rows').value)]:[3,4];
const $ = id => document.getElementById(id);
let items={}, active, checked=new Set(), image, original=false, grid=false, zoom=1;
let generation=0, frame=0, playing=true, timer, dirty=false;
const msg=(s,w=false)=>{$('message').textContent=s;$('message').classList.toggle('warn',w)};
async function post(path, body={}, headers={}) {
  const r=await fetch('/'+path,{method:'POST',headers,body:body instanceof File?body:JSON.stringify(body)});
  if(!r.ok) throw Error(await r.json());
  return path==='image'?r:r.json();
}
function click(id,fn){$(id).onclick=()=>Promise.resolve().then(fn).catch(e=>msg(e.message,true))}
function gallery(){
  $('gallery').replaceChildren();
  let n=0;
  for(const [id,m] of Object.entries(items)){
    if(!m.name.toLowerCase().includes($('search').value.toLowerCase()) ||
       ($('filter').value && m.category!==$('filter').value))continue;
    n++;
    const card=document.createElement('button');
    card.className='tile'+(id===active?' on':'');
    card.dataset.id=id;card.title=m.name;
    card.innerHTML='<input aria-label="Batch selection" type="checkbox">'+
      (m.error?'<i>Failed</i>':'<img loading="lazy" alt="" src="/thumb/'+id+'">')+'<span></span>';
    card.lastChild.textContent=m.name.split('/').pop();
    card.firstChild.checked=checked.has(id);
    card.firstChild.onclick=e=>{e.stopPropagation();e.target.checked?checked.add(id):checked.delete(id);selection()};
    card.onclick=()=>choose(id);
    $('gallery').append(card);
  }
  $('count').textContent=n;selection();
}
function selection() {
  $('selection').textContent=checked.size?checked.size+' checked · batch uses saved edits':'Current file · saved edits';
  $('apply').disabled=!checked.size;
}
async function refresh(){
  const data=await post('list');items=data.items;
  if(!$('category').length){
    $('filter').add(new Option('All categories',''));
    for(const c of data.categories)for(const id of ['filter','category'])$(id).add(new Option(c,c));
  }
  gallery();
  if(!active && Object.keys(items).length)choose(Object.keys(items)[0]);
}
function fill(s){
  $('scale').value=s.scale??1;$('pad').value=s.pad??0;$('crop').value=s.crop||'';
  $('remove').checked=!!s.key;$('key').value=s.key||'#ff00ff';
  $('walk').checked=!!(s.walk||s.grid);$('mapping').hidden=!(s.walk||s.grid);
  $('cell').value=s.cell||[48,48];
  if(sheet){[$('poses').value,$('rows').value]=s.grid||[4,4];return}
  $('poses').value=(s.poses||[0,1,2]).map(i=>i+1);
  $('rows').value=(s.rows||[0,1,2,3]).map(i=>i+1);
}
function choose(id){
  if(dirty&&!confirm('Discard unsaved edits?'))return;
  dirty=false;active=id;original=false;const m=items[id];
  $('controls').disabled=!!m.error;
  $('empty').hidden=true;$('name').textContent=m.name;
  for(const k of ['source','terms','category'])$(k).value=m[k]||'';
  for(const k of ['cleared','reviewed'])$(k).checked=!!m[k];
  fill(m.settings);gallery();
  zoom=[8,4,2,1].find(z=>m.width*z<=$('stage').clientWidth && m.height*z<=$('stage').clientHeight)||1;
  preview();
}
const nums=(id,offset=0)=>$(id).value.split(',').map(x=>Number(x)-offset);
function settings(){
  const s={scale:+$('scale').value,pad:+$('pad').value};
  if($('crop').value)s.crop=nums('crop');
  if($('remove').checked)s.key=$('key').value;
  if($('walk').checked)Object.assign(s,sheet?{cell:nums('cell'),grid:dimensions()}:{walk:true,cell:nums('cell'),poses:nums('poses',1),rows:nums('rows',1)});
  return s;
}
function draw(){
  if(!image)return;
  const c=$('canvas'),ctx=c.getContext('2d');
  c.width=image.width;c.height=image.height;
  c.style.width=c.width*zoom+'px';c.style.height=c.height*zoom+'px';
  ctx.drawImage(image,0,0);
  $('zoom').textContent=zoom+'×';
  $('size').textContent=c.width+' × '+c.height+' px';
  if(grid){
    const [w,h]=$('walk').checked&&!original?[c.width/dimensions()[0],c.height/dimensions()[1]]:nums('cell');
    ctx.fillStyle='#b5ec8899';
    if(w>=1&&h>=1){
      for(let x=w;x<c.width;x+=w)ctx.fillRect(x,0,1,c.height);
      for(let y=h;y<c.height;y+=h)ctx.fillRect(0,y,c.width,1);
    }
  }
  animate();
}
function animate(){
  if(!image||$('animation').hidden)return;
  document.querySelectorAll('#directions canvas').forEach((c,i)=>{
    const ctx=c.getContext('2d'), w=image.width/dimensions()[0],h=image.height/dimensions()[1];
    c.width=c.clientWidth;c.height=90;
    const z=Math.min(c.width/w,82/h,4), r=z>=1?Math.floor(z):z;
    ctx.imageSmoothingEnabled=false;
    ctx.drawImage(image,(sheet?frame%dimensions()[0]:[1,2,1,0][frame%4])*w,(sheet?Math.floor(frame/dimensions()[0])%dimensions()[1]:i)*h,w,h,Math.floor((c.width-w*r)/2),84-h*r,w*r,h*r);
    ctx.fillStyle='#b5ec88aa';ctx.fillRect(0,84,c.width,1);
  });
}
async function preview(){
  const seq=++generation,m=items[active];clearTimeout(timer);
  $('canvas').hidden=$('animation').hidden=true;
  if(!m)return;
  original=original||m.frames>1;
  $('original').classList.toggle('on',original);
  if(m.error){$('size').textContent='';return msg(m.error,true)}
  async function load(i){
    try{
      const response=await post('image',{id:active,original,frame:i,settings:settings()});
      const notes=JSON.parse(response.headers.get('X-Notes'));
      const bitmap=await createImageBitmap(await response.blob());
      if(seq!==generation){bitmap.close();return}
      image?.close();image=bitmap;
      $('canvas').hidden=false;
      $('animation').hidden=original||!$('walk').checked;
      draw();
      if(m.frames>1){
        msg('Animated source · preview only');
        timer=setTimeout(()=>load((i+1)%m.frames),Math.max(40,notes[0]||100));
      }else msg(original?'Original':notes.join(' · ')||(dirty?'Unsaved preview':'Saved settings'),!original&&notes.length);
    }catch(e){if(seq===generation)msg(e.message,true)}
  }
  await load(0);
}
for(const label of sheet?['Sheet']:['Down','Left','Right','Up']){
  const box=document.createElement('div');box.append(document.createElement('canvas'),label);$('directions').append(box);
}
let tick;
function clock(){
  clearInterval(tick);$('rate').textContent=$('fps').value+' fps';
  if(playing)tick=setInterval(()=>{frame++;animate()},1000/+$('fps').value);
  $('play').textContent=playing?'Pause':'Play';
}
clock();$('fps').oninput=clock;
click('play',()=>{playing=!playing;clock()});
click('step',()=>{playing=false;frame++;clock();animate()});
click('plus',()=>{zoom=Math.min(16,zoom*2);draw()});
click('minus',()=>{zoom=Math.max(.125,zoom/2);draw()});
click('grid',()=>{grid=!grid;$('grid').classList.toggle('on',grid);draw()});
click('bg',()=>$('stage').classList.toggle('contrast'));
click('original',()=>{original=!original;preview()});
$('controls').onchange=e=>{
  dirty=true;
  if(['category','source','terms','cleared','reviewed'].includes(e.target.id))return;
  $('mapping').hidden=!$('walk').checked;$('reviewed').checked=false;original=false;preview();
};
click('reset',()=>{fill({});original=false;dirty=true;$('reviewed').checked=false;preview()});
async function save(){
  await post('save',{ids:[active],values:{source:$('source').value,terms:$('terms').value,
    category:$('category').value,cleared:$('cleared').checked,settings:settings(),reviewed:$('reviewed').checked}});
  dirty=false;await refresh();msg('Saved · original unchanged');
}
click('metadata',save);click('save',save);
click('apply',async()=>{
  if(dirty)return msg('Save the current edits first.',true);
  if(!confirm('Replace settings on checked assets? Rights stay separate.'))return;
  await post('save',{ids:[...checked],values:{settings:settings(),reviewed:false}});
  await refresh();choose(active);msg('Settings copied. Review each animation before export.');
});
function report(lines){$('details').textContent=lines.join('\n');$('report').showModal()}
click('close',()=>$('report').close());
for(const action of ['preview','export'])click(action,async()=>{
  if(dirty)return msg('Save your changes first.',true);
  const ids=checked.size?[...checked]:active?[active]:[];
  if(!ids.length)return msg('Select files first.');
  const rows=await post('batch',{ids,export:action==='export'});
  report(rows.map(r=>items[r.id].name+' · '+r.status+' · '+r.reason));
});
$('search').oninput=$('filter').onchange=gallery;
click('none',()=>{checked.clear();gallery()});
click('all',()=>{checked=new Set([...document.querySelectorAll('.tile')].map(b=>b.dataset.id));gallery()});
click('scan',async()=>{await post('scan');await refresh();msg('Inbox scanned')});
async function upload(files){
  const failed=[];
  for(const [file,path] of files){
    try{
      if(file.size>32*1024*1024)throw Error('Above 32 MiB');
      await post('upload',file,{'X-Name':encodeURIComponent(path)});
    }catch(e){failed.push(path+' · '+e.message)}
  }
  await refresh();if(failed.length)report(failed);
}
for(const [id,input] of [['folder','directory'],['upload','files'],['browse','files']]){
  click(id,()=>$(input).click());
  $(input).onchange=e=>{upload([...e.target.files].map(f=>[f,f.webkitRelativePath.split('/').slice(1).join('/')||f.name]));e.target.value=''};
}
window.ondragover=e=>{e.preventDefault();$('stage').classList.add('drop')};
window.ondragleave=()=>$('stage').classList.remove('drop');
async function collect(entry,prefix=''){
  if(entry.isFile)return [[await new Promise((ok,fail)=>entry.file(ok,fail)),prefix+entry.name]];
  const reader=entry.createReader(),files=[];
  for(;;){
    const chunk=await new Promise((ok,fail)=>reader.readEntries(ok,fail));
    if(!chunk.length)return files;
    for(const child of chunk)files.push(...await collect(child,child.isDirectory?prefix+child.name+'/':prefix));
  }
}
window.ondrop=async e=>{
  e.preventDefault();window.ondragleave();
  const entries=[...e.dataTransfer.items].map(i=>i.webkitGetAsEntry?.()).filter(Boolean);
  if(entries.length)await upload((await Promise.all(entries.map(e=>collect(e)))).flat());
  else await upload([...e.dataTransfer.files].map(f=>[f,f.name]));
};
refresh().catch(e=>msg(e.message,true));
