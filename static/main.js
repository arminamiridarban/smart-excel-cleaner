const el=id=>document.getElementById(id);
let file, version=0, data, mode='after', page=0;
function draw(){
 const n=data[mode].length;
 el('chart').innerHTML=data.views[mode][page];
 el('prev').disabled=!page;
 el('next').disabled=(page+1)*8>=n;
 el('range').textContent='Rows '+(page*8+1)+'–'+Math.min(n,page*8+8)+' of '+n+' previewed • First 6 columns • Export includes all columns and cleaned rows';
 for(const key of ['before','after']) el(key).className=key===mode?'active':'';
}
async function run(download=false){
 if(!file)return;
 const token=++version, form=new FormData();
 form.append('file',file);
 for(const id of ['trim','dedup','dates'])if(el(id).checked)form.append(id,'1');
 form.append('order',el('order').value);
 if(download)form.append('download','1');
 else el('results').hidden=true;
 el('msg').textContent='Processing…';
 try{
 const res=await fetch('/process',{method:'POST',body:form});
 if(!res.ok)throw Error(res.status===413?'File exceeds 5 MB.':(await res.json()).error);
 const value=download?await res.blob():await res.json();
 if(token!==version)return;
 if(download){
 const a=document.createElement('a');a.href=URL.createObjectURL(value);a.download='cleaned.xlsx';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
 }else{data=value;page=0;mode='after';draw();el('results').hidden=false}
 el('msg').textContent=data.stats.review?data.stats.review+' source date cells left unchanged for review.':'';
 }catch(e){if(token===version)el('msg').textContent=e.message}
}
function select(f){if(f){file=f;el('name').textContent=f.name;run()}}
el('choose').onclick=()=>el('file').click();
el('file').onchange=e=>select(e.target.files[0]);
el('drop').ondragover=e=>e.preventDefault();
el('drop').ondrop=e=>{e.preventDefault();select(e.dataTransfer.files[0])};
el('sample').onclick=async()=>select(new File([await (await fetch('/static/orders.csv')).blob()],'orders.csv'));
el('rules').onchange=()=>run();
el('save').onclick=()=>run(true);
for(const key of ['before','after'])el(key).onclick=()=>{mode=key;page=0;draw()};
el('prev').onclick=()=>{page--;draw()};
el('next').onclick=()=>{page++;draw()};
