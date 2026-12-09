PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LinkSnap</title><style>
body{font-family:system-ui,sans-serif;max-width:640px;margin:24px auto;padding:0 14px;background:#f5f7fa;color:#182028}
h1{margin:0 0 2px}.card{background:#fff;border-radius:12px;padding:14px;margin:12px 0;box-shadow:0 1px 4px #0001;word-break:break-all}
input{padding:8px;border:1px solid #ccd6e0;border-radius:8px;width:100%;box-sizing:border-box;margin:3px 0}
button{padding:8px 12px;border:0;border-radius:8px;background:#16736b;color:#fff;cursor:pointer;margin:3px 0}
a{color:#16736b}small{color:#5b6b7a}code{background:#eef3f6;padding:1px 5px;border-radius:5px}#msg{color:#b00020;min-height:1.2em}</style></head><body>
<h1>LinkSnap</h1><small>Demo project, synthetic data. Shorten a link, follow it, count the clicks.</small>
<div class="card"><b>Shorten a URL</b><input id="url" placeholder="https://example.com/page"><input id="code" placeholder="custom 6-char code (optional)">
<button id="mk">Create link</button></div><div id="msg"></div><div id="list"></div>
<script>
const msg=t=>document.getElementById('msg').textContent=t||'';
async function api(u,m,b){const r=await fetch(u,{method:m||'GET',headers:{'Content-Type':'application/json'},body:b?JSON.stringify(b):undefined});
const j=await r.json();if(!r.ok)throw new Error(j.error);return j}
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function load(){const ls=await api('/api/links');const l=document.getElementById('list');l.innerHTML='';
ls.forEach(x=>{const d=document.createElement('div');d.className='card';
d.innerHTML='<a href="/'+x.code+'" target="_blank">/'+x.code+'</a> &rarr; '+esc(x.url)+
'<br><small>'+x.hits+' clicks since '+esc(x.created_at)+'</small><br><button data-del="'+x.code+'" style="background:#7a8894">Delete</button>';l.appendChild(d)})}
document.getElementById('mk').onclick=async()=>{try{msg();await api('/api/links','POST',{url:url.value,code:code.value});url.value=code.value='';load()}catch(e){msg(e.message)}};
document.getElementById('list').onclick=async e=>{if(!e.target.dataset.del)return;try{msg();await api('/api/links/'+e.target.dataset.del,'DELETE');load()}catch(x){msg(x.message)}};
load();</script></body></html>"""
