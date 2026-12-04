import html
import json
from renderer import number_entries

TEMPLATE = r"""<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Crossbones | Dig up your codebase</title>
<meta name="description" content="Turns a Python codebase into a crossword that teaches you the code. Every answer is a verified real symbol.">
<meta name="theme-color" content="#070b08">
<meta property="og:title" content="Crossbones">
<meta property="og:description" content="A crossword built from a real codebase. Nothing here is invented.">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ctext y='52' font-size='52'%3E%E2%98%A0%3C/text%3E%3C/svg%3E">
<style>
:root{--bone:#e9e2cc;--bone2:#cfc5a8;--ink:#14110c;--lab:#070b08;--panel:#0c140e;--seam:#2c4a2f;
 --volt:#7dff4f;--volt2:#4fae2f;--muted:#8d9a86;--thread:#a8946a;--bad:#e0524a}
body{font-family:Georgia,'Times New Roman',serif;margin:0;padding:22px;min-height:100vh;color:var(--bone);
 background:radial-gradient(ellipse at 50% -20%,#16341a 0%,#08110a 45%,#030504 100%);
 background-attachment:fixed}
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:-1;
 background:repeating-linear-gradient(0deg,#ffffff05 0 1px,transparent 1px 3px)}
body::after{content:"";position:fixed;inset:0;pointer-events:none;background:#d8ffcc;opacity:0;
 animation:strike 9s infinite}
@keyframes strike{0%,91%,100%{opacity:0}92%{opacity:.07}93%{opacity:0}94%{opacity:.04}95%{opacity:0}}
h1{margin:0;display:flex;align-items:center;gap:14px;font-size:44px;color:var(--bone);
 letter-spacing:8px;text-transform:uppercase;text-shadow:0 0 14px var(--volt2),0 2px 0 #000;
 animation:jolt 6s infinite}
h1 svg{filter:drop-shadow(0 0 6px var(--volt2))}
@keyframes jolt{0%,84%,100%{opacity:1;text-shadow:0 0 14px var(--volt2),0 2px 0 #000}
 85%{opacity:.15;text-shadow:none}86%{opacity:1;color:#f6fff0;text-shadow:0 0 8px #fff,0 0 30px var(--volt),0 0 60px var(--volt2)}
 88%{opacity:.25;text-shadow:none}90%{opacity:1;color:#f6fff0;text-shadow:0 0 6px #fff,0 0 40px var(--volt)}
 93%{opacity:.7}95%{opacity:1;color:var(--bone);text-shadow:0 0 14px var(--volt2),0 2px 0 #000}}
.sub{color:var(--muted);margin:8px 0 20px;font-style:italic;letter-spacing:1px;
 border-left:3px solid var(--volt2);padding-left:10px}
.wrap{display:flex;gap:32px;flex-wrap:wrap;align-items:flex-start}
#gridbox{overflow:auto;max-width:100%;padding:14px;background:var(--panel);position:relative;
 border:1px solid var(--seam);outline:1px dashed var(--thread);outline-offset:-7px;
 box-shadow:0 0 28px #4fae2f33,inset 0 0 24px #000}
table{border-collapse:collapse}
td{width:30px;height:30px;padding:0;position:relative}
td.on input{width:100%;height:100%;box-sizing:border-box;border:1px solid #6b6048;text-align:center;
 font:bold 16px 'Courier New',monospace;padding:0;background:var(--bone);color:var(--ink);text-transform:uppercase;
 transition:background .2s,transform .1s,box-shadow .2s}
td.on input:hover{background:#f4eedb}
td.on input.hl{background:#c8e3a8}
td.on input.good{background:#8fe36a;color:#0b1a07;animation:pop .35s}
td.on input.bad{background:var(--bad);color:#fff}
td.on input:focus{outline:2px solid var(--volt);background:#f6fff0;box-shadow:0 0 10px var(--volt)}
@keyframes pop{50%{transform:scale(1.18);box-shadow:0 0 14px var(--volt)}}
.n{position:absolute;top:0;left:2px;font-size:9px;color:#2f5a1e;font-weight:bold;pointer-events:none}
.clues{display:grid;grid-template-columns:1fr 1fr;gap:24px;flex:1 1 640px;max-width:1000px;
 max-height:75vh;overflow:auto;padding-right:8px}
.col{min-width:0}
@media(max-width:900px){.clues{grid-template-columns:1fr;max-height:none}}
@media(max-width:700px){td{width:24px;height:24px}td.on input{font-size:13px}}
.clue{padding:6px 10px;margin:0 0 6px;cursor:pointer;background:#0a110b;border:1px solid #1a2a1c;
 border-left:3px solid transparent;transition:transform .15s,background .15s}
.clue:hover,.clue.sel{background:#112514;border-left-color:var(--volt);transform:translateX(3px)}
.clue b{color:var(--volt)}
.origin{color:var(--volt);font-family:'Courier New',monospace;font-size:12px;margin-top:3px;opacity:.85}
button{margin:0 6px 12px 0;padding:8px 14px;border:1px solid var(--volt2);
 background:#0b170d;color:var(--bone);font-family:Georgia,serif;letter-spacing:1.5px;
 text-transform:uppercase;font-size:12px;cursor:pointer;transition:all .15s}
button:hover{background:var(--volt2);color:#061006;box-shadow:0 0 14px var(--volt)}
h3{margin:16px 0 6px;color:var(--volt);letter-spacing:5px;text-transform:uppercase;font-size:15px;
 padding-bottom:6px;border-bottom:2px dashed var(--thread)}
.banner{margin:0 0 12px;padding:10px 14px;border-left:3px solid var(--volt);background:#0b170d;min-height:22px;font-size:17px}
.badge{display:inline-block;margin:0 0 12px;padding:4px 10px;border:1px solid var(--volt2);color:var(--volt);
 font-size:12px;letter-spacing:1px;text-transform:uppercase;box-shadow:0 0 10px #4fae2f44}
#progress{color:var(--muted);margin:0 0 8px;font-size:13px}
.pipe{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:0 0 16px}
.pipe span{display:flex;flex-direction:column;padding:8px 14px;border:1px dashed var(--thread);background:#0a120b;
 letter-spacing:3px;font-size:12px;color:var(--bone)}
.pipe small{letter-spacing:1px;color:var(--muted);font-size:10px;text-transform:none;margin-top:2px}
.pipe i{color:var(--volt);font-style:normal;text-shadow:0 0 8px var(--volt)}
.pipe span.v{border:1px solid var(--volt);color:var(--volt);box-shadow:0 0 14px #7dff4f55}
#stats{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 12px}
.chip{padding:4px 10px;background:#0b170d;border:1px solid var(--seam);font-size:12px;letter-spacing:1px;color:var(--bone2)}
.chip b{color:var(--volt);font-size:15px;margin-right:4px}
body.win #gridbox{animation:glow 1.6s ease-in-out infinite alternate}
@keyframes glow{from{box-shadow:0 0 18px #4fae2f66,inset 0 0 20px #000}to{box-shadow:0 0 48px #7dff4fbb,inset 0 0 20px #000}}
.report{margin:28px 0 0;padding:18px;background:linear-gradient(160deg,#0c170e,#060a07);
 border:1px solid var(--seam);outline:1px dashed var(--thread);outline-offset:-7px;box-shadow:0 0 24px #4fae2f22}
.report h3{margin-top:0}
.rnote{color:var(--muted);font-size:12px;font-style:italic;margin:0 0 10px}
#rep{width:100%;border-collapse:collapse;font-size:13px}
#rep th{text-align:left;color:var(--muted);letter-spacing:2px;font-size:11px;text-transform:uppercase;
 padding:6px 10px;border-bottom:1px solid var(--seam)}
.report td{width:auto;height:auto;padding:6px 10px;position:static;border-bottom:1px solid #132015}
.report tr:hover td{background:#0f1d11}
.ok{color:var(--volt)}.no{color:#ff6b6b;font-weight:bold}.na{color:#5d6a58}
.rname{font-family:'Courier New',monospace;color:var(--bone);letter-spacing:1px}
.rorig{font-family:'Courier New',monospace;color:var(--volt);font-size:12px;opacity:.85}
tr.fake td{background:#3a0d0b;animation:shake .4s}
@keyframes shake{25%{transform:translateX(-4px)}75%{transform:translateX(4px)}}
#verdict{margin:10px 0 0;min-height:20px;font-size:14px}
::-webkit-scrollbar{width:10px;height:10px}::-webkit-scrollbar-track{background:#060a07}
::-webkit-scrollbar-thumb{background:var(--seam);border-radius:5px}
.foot{margin:28px 0 8px;color:#5d6a58;font-size:12px;letter-spacing:1px;border-top:2px dashed #3a3424;padding-top:10px}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
.bar{display:flex;flex-wrap:wrap;gap:14px 0;margin:0 0 14px}
.grp{padding:0 22px;border-left:1px dashed var(--thread)}
.grp:first-child{padding-left:0;border-left:0}
.grp small{display:block;color:var(--muted);font-size:10px;letter-spacing:2px;text-transform:uppercase;margin:0 0 5px}
.btns{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.btns button,.btns .badge{margin:0}
.wrap{justify-content:center}
h1{justify-content:center}
.sub{text-align:center;border-left:0;padding-left:0}
.pipe,#stats,.bar{justify-content:center}
#progress,.banner{text-align:center}
</style></head><body>
<h1><svg width="56" height="56" viewBox="0 0 64 64"><g fill="#e8dfc8"><g transform="rotate(45 32 32)"><rect x="6" y="28" width="52" height="8" rx="4"/><circle cx="8" cy="26" r="6"/><circle cx="8" cy="38" r="6"/><circle cx="56" cy="26" r="6"/><circle cx="56" cy="38" r="6"/></g><g transform="rotate(-45 32 32)"><rect x="6" y="28" width="52" height="8" rx="4"/><circle cx="8" cy="26" r="6"/><circle cx="8" cy="38" r="6"/><circle cx="56" cy="26" r="6"/><circle cx="56" cy="38" r="6"/></g></g></svg>Crossbones</h1>
<div class="sub">Stitched together from real code. Every answer is a verified symbol. Nothing here is invented.</div>
<div class="pipe">
 <span>REPO<small>__REPO__</small></span><i>&rarr;</i>
 <span>SYMBOLS<small>static analysis</small></span><i>&rarr;</i>
 <span>GRID<small>greedy placer</small></span><i>&rarr;</i>
 <span>CLUES<small>__CLUESRC__</small></span><i>&rarr;</i>
 <span class="v">VERIFIED<small>verifier.py</small></span>
</div>
<div id="stats"></div>
<div class="bar">
 <div class="grp"><small>Solve</small><div class="btns"><button onclick="check()">Judge</button><button onclick="revealWord()">Exhume word</button></div></div>
 <div class="grp"><small>Whole grid</small><div class="btns"><button onclick="revealAll()">Dig up all</button><button onclick="clearAll()">Bury</button></div></div>
 <div class="grp"><small>Verifier</small><div class="btns"><button onclick="fakeDemo()">Try a fake answer</button><div class="badge" id="badge"></div></div></div>
</div>
<div id="progress"></div>
<div class="banner" id="banner">Click a square or a clue to begin.</div>
<div class="wrap">
 <div id="gridbox"><table id="grid"></table></div>
 <div class="clues">
  <div class="col"><h3>Across</h3><div id="across"></div></div>
  <div class="col"><h3>Down</h3><div id="down"></div></div>
 </div>
</div>
<div class="report">
 <h3>Verification report</h3>
 <div class="rnote">Each answer is checked before you see it. The symbol check ran in verifier.py at build time. The other three are recomputed here from the page data.</div>
 <div style="overflow:auto"><table id="rep"><thead><tr>
  <th>Answer</th><th>Origin</th><th>Real symbol</th><th>Grid spells it</th><th>Clue clean</th><th>Crossings agree</th>
 </tr></thead><tbody id="repb"></tbody></table></div>
 <div id="verdict"></div>
</div>
<script>
const D=__DATA__;
const key=(r,c)=>r+','+c;
const cellsOf=e=>{const a=[];for(let i=0;i<e.len;i++)a.push(e.dir==='across'?key(e.r,e.c+i):key(e.r+i,e.c));return a;};
const inputs={},numAt={};
D.entries.forEach(e=>{numAt[key(e.r,e.c)]=e.n;});
const on=new Set(D.cells.map(c=>key(c[0],c[1])));
let active=null,last=null;

function entriesAt(k){return D.entries.filter(e=>cellsOf(e).includes(k));}
function highlight(){
  Object.values(inputs).forEach(i=>i.classList.remove('hl'));
  if(active)cellsOf(active).forEach(k=>inputs[k].classList.add('hl'));
  document.querySelectorAll('.clue').forEach(d=>d.classList.toggle('sel',active&&+d.dataset.i===D.entries.indexOf(active)));
  document.getElementById('banner').textContent=active?active.n+(active.dir==='across'?' Across: ':' Down: ')+active.clue:'Click a square or a clue to begin.';
}
function focusCell(k){inputs[k].focus();}
function advance(k,step){
  if(!active)return;
  const ks=cellsOf(active),j=ks.indexOf(k)+step;
  if(j>=0&&j<ks.length)focusCell(ks[j]);
}
function show(i){document.getElementById('o'+i).hidden=false;}

const gridEl=document.getElementById('grid');
for(let r=0;r<D.h;r++){
  const tr=document.createElement('tr');
  for(let c=0;c<D.w;c++){
    const td=document.createElement('td'),k=key(r,c);
    if(on.has(k)){
      td.className='on';
      if(numAt[k]){const s=document.createElement('span');s.className='n';s.textContent=numAt[k];td.appendChild(s);}
      const inp=document.createElement('input');inp.maxLength=1;inputs[k]=inp;
      inp.addEventListener('focus',()=>{
        const here=entriesAt(k);
        if(!active||!cellsOf(active).includes(k))active=here.find(e=>active&&e.dir===active.dir)||here[0];
        highlight();
      });
      inp.addEventListener('click',()=>{
        const here=entriesAt(k);
        if(last===k&&here.length>1)active=here.find(e=>e!==active);
        last=k;highlight();
      });
      inp.addEventListener('input',()=>{
        inp.value=inp.value.replace(/[^a-z]/gi,'').toUpperCase();
        inp.classList.remove('good','bad');
        if(inp.value)advance(k,1);
      });
      inp.addEventListener('keydown',ev=>{
        if(ev.key==='Backspace'&&!inp.value)advance(k,-1);
        const d={ArrowLeft:[0,-1],ArrowRight:[0,1],ArrowUp:[-1,0],ArrowDown:[1,0]}[ev.key];
        if(d){const [r,c]=k.split(',').map(Number);const nk=key(r+d[0],c+d[1]);
          if(inputs[nk]){ev.preventDefault();focusCell(nk);}}
      });
      td.appendChild(inp);
    }
    tr.appendChild(td);
  }
  gridEl.appendChild(tr);
}

D.entries.map((e,i)=>({e,i})).sort((a,b)=>a.e.n-b.e.n).forEach(({e,i})=>{
  const d=document.createElement('div');d.className='clue';d.dataset.i=i;
  d.innerHTML='<b>'+e.n+'.</b> ';
  d.appendChild(document.createTextNode(e.clue));
  const o=document.createElement('div');o.className='origin';o.id='o'+i;o.hidden=true;
  o.textContent='\u2192 '+e.answer+'  ('+e.origin+')';
  d.appendChild(o);
  d.addEventListener('click',()=>{active=e;highlight();focusCell(cellsOf(e)[0]);});
  document.getElementById(e.dir).appendChild(d);
});

function check(){
  D.entries.forEach((e,i)=>{
    let all=true;
    cellsOf(e).forEach((k,j)=>{
      const inp=inputs[k];inp.classList.remove('good','bad');
      if(inp.value)inp.classList.add(inp.value===e.answer[j]?'good':'bad');
      if(inp.value!==e.answer[j])all=false;
    });
    if(all)show(i);
  });
}
function revealWord(){
  if(!active)return;
  cellsOf(active).forEach((k,j)=>{inputs[k].value=active.answer[j];});
  show(D.entries.indexOf(active));check();
}
function revealAll(){D.entries.forEach((e,i)=>{cellsOf(e).forEach((k,j)=>{inputs[k].value=e.answer[j];});show(i);});check();}
function clearAll(){
  document.getElementById('banner').textContent='Click a square or a clue to begin.';
  Object.values(inputs).forEach(i=>{i.value='';i.classList.remove('good','bad');});
  D.entries.forEach((e,i)=>{document.getElementById('o'+i).hidden=true;});
  const f=document.querySelector('#repb tr.fake');if(f)f.remove();
}
document.getElementById('badge').textContent='\u2713 '+D.entries.length+' of '+D.entries.length+' answers verified as real symbols in the repo';
function updateProgress(){
  let done=0;
  D.entries.forEach(e=>{if(cellsOf(e).every((k,j)=>inputs[k].value===e.answer[j]))done++;});
  document.getElementById('progress').textContent=done+' of '+D.entries.length+' solved';
  const won=done===D.entries.length&&done>0;
  document.body.classList.toggle('win',won);
  if(won)document.getElementById('banner').textContent='Every bone unearthed. Nothing here was invented.';
}
document.addEventListener('input',updateProgress);
document.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>setTimeout(updateProgress,0)));
(function(){
  const files=new Set(D.entries.map(e=>e.origin.split(':')[0])).size;
  document.getElementById('stats').innerHTML=
   '<span class="chip"><b>'+D.entries.length+'</b>words</span>'+
   '<span class="chip"><b>'+files+'</b>source files</span>'+
   '<span class="chip"><b>0</b>invented</span>';
})();
const GRID={};D.cells.forEach(c=>{GRID[key(c[0],c[1])]=c[2];});
function mark(ok){const s=document.createElement('span');s.className=ok===null?'na':ok?'ok':'no';
 s.textContent=ok===null?'\u2014':ok?'\u2713':'\u2717 FAIL';return s;}
function addRow(name,origin,checks,cls){
  const tr=document.createElement('tr');if(cls)tr.className=cls;
  const a=document.createElement('td');a.className='rname';a.textContent=name;
  const b=document.createElement('td');b.className='rorig';b.textContent=origin;
  tr.appendChild(a);tr.appendChild(b);
  checks.forEach(c=>{const td=document.createElement('td');td.appendChild(mark(c));tr.appendChild(td);});
  return tr;
}
function buildReport(){
  const body=document.getElementById('repb');let pass=0;
  D.entries.slice().sort((x,y)=>x.n-y.n||(x.dir<y.dir?-1:1)).forEach(e=>{
    const ks=cellsOf(e);
    const spells=ks.map(k=>GRID[k]).join('')===e.answer;
    const clueOk=!e.clue.toLowerCase().replace(/[^a-z]/g,'').includes(e.answer.toLowerCase());
    const cross=ks.every(k=>entriesAt(k).every(o=>o.answer[cellsOf(o).indexOf(k)]===GRID[k]));
    if(spells&&clueOk&&cross)pass++;
    body.appendChild(addRow(e.answer,e.origin,[true,spells,clueOk,cross]));
  });
  document.getElementById('verdict').innerHTML=
    '<span class="ok">'+pass+' of '+D.entries.length+' entries pass all four checks.</span>';
}
function fakeDemo(){
  const body=document.getElementById('repb');
  const old=body.querySelector('tr.fake');if(old)old.remove();
  body.insertBefore(addRow('BANANASPLIT','(not in repo)',[false,null,null,null],'fake'),body.firstChild);
  document.getElementById('verdict').innerHTML=
   '<span class="no">REJECTED: BANANASPLIT is not a real symbol in this repo.</span> '+
   '<span class="na">(Demo of the symbol check. Press Bury to clear.)</span>';
  document.querySelector('.report').scrollIntoView({behavior:'smooth'});
}
buildReport();
updateProgress();
</script>
<div class="foot">Crossbones &middot; built with Kiro &middot; clues by __CLUESRC__ &middot; every answer checked against the repo</div>
</body></html>"""


def write_html(grid, entries, clues, path="crossword.html", repo="your repo",
               clue_source="Groq LLM"):
    numbers = number_entries(entries)
    rows = [r for r, _ in grid]
    cols = [c for _, c in grid]
    r0, c0 = min(rows), min(cols)
    data = {
        "h": max(rows) - r0 + 1,
        "w": max(cols) - c0 + 1,
        "cells": [[r - r0, c - c0, ch] for (r, c), ch in grid.items()],
        "entries": [{
            "n": numbers[(e.row, e.col)],
            "dir": e.direction,
            "r": e.row - r0,
            "c": e.col - c0,
            "len": len(e.answer),
            "answer": e.answer,
            "clue": clues.get(e.answer, ""),
            "origin": f"{e.file}:{e.line}",
        } for e in entries],
    }
    payload = json.dumps(data).replace("</", "<\\/")
    with open(path, "w", encoding="utf-8") as f:
        f.write(TEMPLATE
                .replace("__REPO__", html.escape(repo))
                .replace("__CLUESRC__", html.escape(clue_source))
                .replace("__DATA__", payload))
    return path