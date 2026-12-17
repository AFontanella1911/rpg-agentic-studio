'use strict';
const byId=id=>document.getElementById(id);
const slots=['base','outfit','hair'];
const request=async (path,body={})=>{
    const response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const result=await response.json();
    if(!response.ok)throw Error(result);
    return result;
};
const panels=['Down','Left','Right','Up'].map(label=>{
    const figure=document.createElement('figure'), canvas=document.createElement('canvas');
    const caption=document.createElement('figcaption');
    caption.textContent=label;
    figure.append(canvas,caption);
    byId('strip').append(figure);
    return canvas;
});
let generation=0, current, running=!matchMedia('(prefers-reduced-motion: reduce)').matches;
let zoom=3, tick=0;
function play(active){
    running=active;
    byId('play').textContent=running?'Pause':'Play';
}
function draw(){
    if(!current)return;
    const {image,cell:[w,h],feet}=current;
    const col=Number(byId('frame').value);
    panels.forEach((canvas,row)=>{
        canvas.width=w;
        canvas.height=h;
        canvas.style.width=w*zoom+'px';
        const ctx=canvas.getContext('2d');
        ctx.drawImage(image,col*w,row*h,w,h,0,0,w,h);
        if(byId('guides').checked){
            ctx.fillStyle='#b5ec88aa';
            ctx.fillRect(0,Math.min(h-1,feet[row*3+col]),w,1);
        }
    });
}
function clearPreview(){
    generation++;
    current=null;
    for(const id of ['save','check','export'])byId(id).disabled=true;
    byId('check').checked=false;
    for(const id of ['status','destination','report'])byId(id).textContent='';
    for(const canvas of panels)canvas.width=1;
}
const selection=()=>Object.fromEntries(['name',...slots].map(k=>[k,byId(k).value]));
async function preview(){
    clearPreview();
    const id=generation;
    if(!byId('base').value){
        byId('status').textContent='Select a body. Add 3 × 4 transparent sheets in the library first.';
        return;
    }
    byId('status').textContent='Preparing frames…';
    try{
        const data=await request('/compose',selection());
        if(id!==generation)return;
        const image=new Image();
        image.src='data:image/png;base64,'+data.png;
        await image.decode();
        if(id!==generation)return;
        current={...data,image};
        draw();
        byId('save').disabled=false;
        byId('report').textContent=data.cell.join(' × ')+' px per pose · 12 poses · '+data.file;
        byId('status').textContent=[...data.pending,...data.warnings].join('\n')||'Grid checks passed. Check visual alignment before staging.';
        byId('check').disabled=!!data.pending.length;
    } catch(e){if(id===generation)byId('status').textContent=e.message}
}
async function library(){
    const before=selection();
    clearPreview();
    const id=generation;
    try{
        const data=await request('/list');
        if(id!==generation)return;
        byId('project').textContent=data.project;
        for(const slot of slots){
            const menu=byId(slot);
            menu.replaceChildren(new Option(slot==='base'?'Choose body':'None',''));
            for(const [key,item] of Object.entries(data.items)){
                if(!item.error && item.frames===1)menu.add(new Option(item.name+' · '+key.slice(0,6),key));
            }
            menu.value=before[slot];
        }
        await preview();
    }catch(e){if(id===generation)byId('status').textContent=e.message}
}
byId('refresh').onclick=library;
byId('reset').onclick=()=>{byId('hair').value=byId('outfit').value='';preview()};
for(const slot of slots)byId(slot).onchange=preview;
byId('name').oninput=preview;
byId('frame').oninput=()=>{play(false);draw()};
byId('play').onclick=()=>play(!running);
byId('zoom').onclick=()=>{
    zoom=zoom===1?3:1;
    byId('zoom').textContent=zoom===1?'Enlarge':'View 1×';
    draw();
};
byId('guides').onchange=draw;
byId('save').onclick=()=>{
    if(!current)return;
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([JSON.stringify(current.recipe,null,2)],{type:'application/json'}));
    a.download=current.recipe.name+'.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
byId('load').onchange=async e=>{
    const file=e.target.files[0];
    if(!file)return;
    e.target.value='';
    clearPreview();
    try{
        const recipe=JSON.parse(await file.text());
        if(recipe.version!==1 || !recipe.layers.base)throw Error('Unsupported recipe');
        for(const slot of slots){
            const key=recipe.layers[slot]?.id||'';
            if(!Array.from(byId(slot).options).some(o=>o.value===key))throw Error('Missing layer in this project');
        }
        for(const slot of slots)byId(slot).value=recipe.layers[slot]?.id||'';
        byId('name').value=recipe.name;
        await preview();
    } catch(err){byId('status').textContent=err.message}
};
byId('check').onchange=()=>{byId('export').disabled=!byId('check').checked};
byId('export').onclick=async()=>{
    if(!current || !byId('check').checked)return;
    const id=generation;
    byId('export').disabled=byId('check').disabled=true;
    try{
        const data=await request('/compose',{...selection(),export:true,reviewed:true,revision:current.revision});
        if(id===generation)byId('destination').textContent='art/processed/'+data.file;
    }catch(e){if(id===generation)byId('status').textContent=e.message+' Reload the library before retrying.'}
};
setInterval(()=>{
    if(running && current && !document.hidden){
        byId('frame').value=[1,2,1,0][++tick%4];
        draw();
    }
},200);
play(running);
library();
