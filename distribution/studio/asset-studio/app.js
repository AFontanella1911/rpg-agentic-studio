'use strict';
const gridMode=document.documentElement.dataset.grid==='true';
const dimensions=()=>gridMode?[Number($('poses').value),Number($('rows').value)]:[3,4];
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
    const badge=document.createElement('em');badge.textContent=m.frames>1?'animated':m.error?'failed':gridMode?'image':m.hint?.layout||'review';card.append(badge);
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
  $('project').textContent=data.project+' · '+data.library;$('project').title=data.library;
  if(!$('category').length){
    $('filter').add(new Option('All categories',''));
    for(const c of data.categories)for(const id of ['filter','category'])$(id).add(new Option(c,c));
  }
  gallery();
  if(!active && Object.keys(items).length)choose(Object.keys(items)[0]);
}
function fill(s){
  pixels=s.pixels||[];swaps=s.swaps||[];
  $('edge').checked=!!s.edge;$('tolerance').value=s.tolerance??12;
  $('scale').value=s.scale??1;$('pad').value=s.pad??0;$('crop').value=s.crop||'';
  $('remove').checked=!!s.key;$('key').value=s.key||'#ff00ff';
  $('walk').checked=!!(s.walk||s.grid);$('mapping').hidden=!(s.walk||s.grid);
  $('cell').value=s.cell||[48,48];
  if(gridMode){[$('poses').value,$('rows').value]=s.grid||[4,4];return}
  $('poses').value=(s.poses||[0,1,2]).map(i=>i+1);
  $('rows').value=(s.rows||[0,1,2,3]).map(i=>i+1);
}
function choose(id){
  if(dirty&&!confirm('Discard unsaved edits?'))return;
  dirty=false;active=id;original=false;const m=items[id];
  $('controls').disabled=!!m.error;
  $('empty').hidden=true;$('name').textContent=m.name;
  for(const k of ['source','terms','category','purpose'])$(k).value=m[k]||'';
  for(const k of ['cleared','reviewed'])$(k).checked=!!m[k];
  fill(m.settings);undo=[];redo=[];last=snapshot();buttons();showHint(id);gallery();
  zoom=[8,4,2,1].find(z=>m.width*z<=$('stage').clientWidth && m.height*z<=$('stage').clientHeight)||1;
  preview();
}
const nums=(id,offset=0)=>$(id).value.split(',').map(x=>Number(x)-offset);
function settings(){
  const s={scale:+$('scale').value,pad:+$('pad').value};
  if($('crop').value)s.crop=nums('crop');
  if($('remove').checked)s.key=$('key').value;
  if($('walk').checked)Object.assign(s,gridMode?{cell:nums('cell'),grid:dimensions()}:{walk:true,cell:nums('cell'),poses:nums('poses',1),rows:nums('rows',1)});
  if(s.key&&$('edge').checked)Object.assign(s,{edge:true,tolerance:+$('tolerance').value});
  if(pixels.length)s.pixels=pixels;
  if(swaps.length)s.swaps=swaps;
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
    ctx.drawImage(image,(gridMode?frame%dimensions()[0]:[1,2,1,0][frame%4])*w,(gridMode?Math.floor(frame/dimensions()[0])%dimensions()[1]:i)*h,w,h,Math.floor((c.width-w*r)/2),84-h*r,w*r,h*r);
    ctx.fillStyle='#b5ec88aa';ctx.fillRect(0,84,c.width,1);
  });
}
async function preview(){
  const seq=++generation,m=items[active];clearTimeout(timer);
  $('canvas').hidden=$('animation').hidden=true;
  if(!m)return;
  original=original||m.frames>1;
  $('original').classList.toggle('on',original);
  if(m.error){image?.close();image=null;$('size').textContent='';return msg(m.error,true)}
  async function load(i){
    try{
      const response=await post('image',{id:active,original,frame:i,settings:settings()});
      const notes=JSON.parse(response.headers.get('X-Notes'));
      const bitmap=await createImageBitmap(await response.blob());
      if(seq!==generation){bitmap.close();return}
      image?.close();image=bitmap;
      $('canvas').hidden=false;
      $('animation').hidden=original||!$('walk').checked;
      draw();choices();
      if(m.frames>1){
        msg('Animated source · preview only');
        timer=setTimeout(()=>load((i+1)%m.frames),Math.max(40,notes[0]||100));
      }else msg(original?'Original':notes.join(' · ')||(dirty?'Unsaved preview':'Saved settings'),!original&&notes.length);
    }catch(e){if(seq===generation)msg(e.message,true)}
  }
  await load(0);
}
for(const label of gridMode?['Sheet']:['Down','Left','Right','Up']){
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
  if(['category','source','terms','purpose','cleared','reviewed'].includes(e.target.id))return;
  $('mapping').hidden=!$('walk').checked;
  if(['crop','walk','cell','poses','rows'].includes(e.target.id))pixels=[];
  change();
};
click('reset',()=>{fill({});change()});
async function save(){
  await post('save',{ids:[active],values:{purpose:$('purpose').value,source:$('source').value,terms:$('terms').value,
    category:$('category').value,cleared:$('cleared').checked,settings:settings(),reviewed:$('reviewed').checked}});
  dirty=false;await refresh();msg('Saved · original unchanged');
}
click('metadata',save);click('save',save);
click('apply',async()=>{
  if(dirty)return msg('Save the current edits first.',true);
  if(!confirm('Replace settings on checked assets? Rights stay separate.'))return;
  const skipped=await post('transfer',{ids:[...checked],source:active});
  await refresh();choose(active);msg('Settings copied · '+skipped.length+' incompatible or locally edited files skipped');
});
function report(lines){$('details').textContent=lines.join('\n');$('report').showModal()}
click('close',()=>$('report').close());
for(const action of ['preview','export'])click(action,async()=>{
  if(dirty)return msg('Save your changes first.',true);
  const ids=checked.size?[...checked]:active?[active]:[];
  if(!ids.length)return msg('Select files first.');
  const rows=await post('batch',{ids,export:action==='export'});
  report(rows.map(r=>items[r.id].name+' · '+r.status+' · '+r.reason+(r.destination?'\n'+r.source+' · '+r.terms+' · '+(r.purpose||'Use unspecified')+'\nProposed: '+r.destination+'\n':'')));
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
let pixels=[],swaps=[],undo=[],redo=[],last,tool='pick',stroke=null;
function snapshot(){return JSON.stringify(settings())}
function buttons(){
  $('undo').disabled=!undo.length;$('redo').disabled=!redo.length;
  for(const id of ['pen','erase','pick'])$(id).classList.toggle('on',tool===id);
}
function change(){
  const next=snapshot();
  if(next!==last){undo.push(last);if(undo.length>80)undo.shift();redo=[];last=next}
  dirty=true;original=false;$('reviewed').checked=false;buttons();preview();
}
function travel(from,to){
  if(!from.length)return;
  to.push(last);last=from.pop();fill(JSON.parse(last));change();
}
click('undo',()=>travel(undo,redo));click('redo',()=>travel(redo,undo));
for(const id of ['pen','erase','pick'])click(id,()=>{tool=id;buttons()});
click('swap',()=>{
  if(!active||original||items[active].error)return msg('Select the editable preview first.',true);
  swaps.push([$('ink').value,$('target').value]);change();
});
click('useInk',()=>{$('remove').checked=true;$('key').value=$('ink').value;change()});
function coord(e){
  const c=$('canvas'),r=c.getBoundingClientRect();
  return [Math.floor((e.clientX-r.left)*c.width/r.width),Math.floor((e.clientY-r.top)*c.height/r.height)];
}
function dab(e){
  const [x,y]=coord(e),s=settings(),scale=s.scale,pad=s.pad;
  if(x<0||y<0||x>=image.width||y>=image.height)return;
  const [cols,rows]=s.grid||(s.walk?[3,4]:[1,1]);
  const w=image.width/cols,h=image.height/rows;
  if(x%w<pad||x%w>=w-pad||y%h<pad||y%h>=h-pad)return;
  const px=Math.floor((x-pad*(1+2*Math.floor(x/w)))/scale);
  const py=Math.floor((y-pad*(1+2*Math.floor(y/h)))/scale);
  const ink=tool==='erase'?null:$('ink').value;
  stroke.set(px+','+py,[px,py,ink]);
  const ctx=$('canvas').getContext('2d');
  ctx.fillStyle=ink||'#000';
  ctx[ink?'fillRect':'clearRect'](x-(x%w-pad)%scale,y-(y%h-pad)%scale,scale,scale);
}
$('canvas').onpointerdown=e=>{
  if(tool==='pick'){
    const c=document.createElement('canvas'),ctx=c.getContext('2d');
    const [x,y]=coord(e);ctx.drawImage(image,-x,-y);
    $('ink').value='#'+Array.from(ctx.getImageData(0,0,1,1).data.slice(0,3),v=>v.toString(16).padStart(2,'0')).join('');
    return msg('Picked '+$('ink').value);
  }
  if(original)return msg('Switch off Original to edit.',true);
  $('canvas').setPointerCapture(e.pointerId);
  stroke=new Map(pixels.map(p=>[p[0]+','+p[1],p]));dab(e);
};
$('canvas').onpointermove=e=>{if(stroke)dab(e)};
$('canvas').onlostpointercapture=()=>{if(stroke){pixels=Array.from(stroke.values());stroke=null;change()}};
function icon(parent,img,x,y,w,h,label,fn){
  const c=document.createElement('canvas'),b=document.createElement('button');
  c.width=w;c.height=h;c.getContext('2d').drawImage(img,x,y,w,h,0,0,w,h);
  b.append(c,label);b.onclick=fn;parent.append(b);return b;
}
let sheet;
function choices(){
  if(gridMode)return;
  $('order').replaceChildren();
  if(!image||original||!$('walk').checked)return;
  const w=image.width/3,h=image.height/4;
  for(const [id,names] of [['poses',['1','2','3']],['rows',['Down','Left','Right','Up']]]){
    const text=document.createElement('span');text.textContent='Click two '+id+' to swap';$('order').append(text);
    let first=null;
    names.forEach((name,i)=>{
      const b=icon($('order'),image,id==='poses'?i*w:w,id==='rows'?i*h:0,w,h,name,()=>{
        if(first===null){first=i;b.classList.add('chosen');return}
        const arr=nums(id);[arr[i],arr[first]]=[arr[first],arr[i]];$(id).value=arr;
        const axis=id==='poses'?0:1, size=nums('cell')[axis];
        pixels=pixels.map(point=>{
          const copy=point.slice(), pos=Math.floor(point[axis]/size);
          if(pos===first||pos===i)copy[axis]+=((pos===first?i:first)-pos)*size;
          return copy;
        });
        change();
      });
    });
  }
}
function layout(eight){
  if(!sheet)return;
  const w=sheet.width/(eight?12:3),h=sheet.height/(eight?8:4);
  if(!Number.isInteger(w)||!Number.isInteger(h))return msg('Grid does not fit. Enter a manual crop and cell size.',true);
  function select(index){
    if((pixels.length||swaps.length)&&!confirm('Start a new extraction and clear current touch-ups?'))return;
    const x=(index%4)*3*w,y=Math.floor(index/4)*4*h;
    fill({walk:true,cell:[w,h],crop:[x,y,w*3,h*4]});
    grid=true;$('grid').classList.add('on');
    [...$('actors').children].forEach((b,i)=>b.classList.toggle('on',i===index));
    zoom=Math.max(1,Math.min(8,Math.floor($('stage').clientHeight/(4*h))));
    change();
  }
  $('actors').replaceChildren();
  if(!eight)return select(0);
  for(let i=0;i<8;i++)icon($('actors'),sheet,(i%4*3+1)*w,Math.floor(i/4)*4*h,w,h,String(i+1),()=>select(i));
}
if(!gridMode){click('single',()=>layout(false));click('eight',()=>layout(true));}
async function showHint(id){
  if(gridMode)return;
  sheet?.close();sheet=null;$('actors').replaceChildren();
  const m=items[id],hint=m.hint;
  $('hint').textContent=hint?hint.layout.toUpperCase()+' · '+hint.reason:'';
  if(m.error||m.frames!==1)return;
  const r=await post('image',{id,original:true});
  const bitmap=await createImageBitmap(await r.blob());
  if(active!==id){bitmap.close();return}
  sheet=bitmap;
  if(hint?.layout==='eight')layout(true);
}

refresh().catch(e=>msg(e.message,true));
