import sys
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a)); s=s.replace(a,b)
# helpers
rep('function shareSheet(id){','''const IPADURL='https://carswellmandy.github.io/test-kitchen-ipad/';
const canIpad=()=>!window.__IPAD&&typeof CompressionStream!=='undefined';
async function ipadLink(rs){const list=rs.filter(Boolean).map(r=>{const o={...r};['id','photo','photos','pdf','paused'].forEach(k=>delete o[k]);return {id:r.id,r:o}});
  const st=new Blob([JSON.stringify({v:2,list})]).stream().pipeThrough(new CompressionStream('deflate-raw'));
  const b=new Uint8Array(await new Response(st).arrayBuffer());let x='';for(let i=0;i<b.length;i+=8192)x+=String.fromCharCode.apply(null,b.subarray(i,i+8192));
  return IPADURL+'#add='+btoa(x).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'')}
async function sendIpad(rs,msg){let u;try{u=await ipadLink(rs)}catch(e){msg('Could not make the iPad link.');return}
  try{if(navigator.share){await navigator.share({title:rs.length===1?rs[0].title:rs.length+' recipes',url:u});return}}catch(e){if(e&&e.name==='AbortError')return}
  try{await navigator.clipboard.writeText(u);msg('Link copied. Paste it into Safari on the iPad, or text it to yourself.')}catch(e){msg('Sharing is not available here.')}}
function shareSheet(id){''')
# share sheet option
rep('''  <button class="opt" id="shLink"><b>Send the app link</b>''',
'''  ${canIpad()?`<button class="opt" id="shIpad"><b>Send to the kitchen iPad</b><span>AirDrop it to the kitchen iPad and it opens there, ready to bake.</span></button>`:''}
  <button class="opt" id="shLink"><b>Send the app link</b>''')
rep('''  $('#shLink').onclick=async()=>{''','''  {const b=$('#shIpad');if(b)b.onclick=()=>sendIpad([S.recipes[id]||r],msg)}
  $('#shLink').onclick=async()=>{''')
# saved screen after adding
rep('let stop=false,ok=0,last=null;const saved=[];','let stop=false,ok=0,last=null;const saved=[],okIds=[];')
rep('ok++;last=id;','ok++;last=id;okIds.push(id);')
rep('''  if(box){box.innerHTML=`<button class="p" id="qDone">${q.length===1&&last?'Open recipe':'Done'}</button>`;''',
'''  if(box){box.innerHTML=`<button class="p" id="qDone">${q.length===1&&last?'Open recipe':'Done'}</button>${okIds.length&&canIpad()?`<button id="qIpad">Send to iPad</button>`:''}`;
    {const b=$('#qIpad');if(b)b.onclick=()=>sendIpad(okIds.map(i=>S.recipes[i]),t=>{let m=$('#qIpM');if(!m){box.insertAdjacentHTML('afterend','<p class="small mute" id="qIpM"></p>');m=$('#qIpM')}m.textContent=t})}''')
open(out,'w',encoding='utf-8').write(s)
print('ok')
