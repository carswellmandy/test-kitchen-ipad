import sys
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a)); s=s.replace(a,b)
rep('''  <button class="opt" id="shLink"><b>Send the app link</b>''',
'''  ${window.__IPAD||typeof CompressionStream==='undefined'?'':`<button class="opt" id="shIpad"><b>Send to the old iPad</b><span>AirDrop it to the kitchen iPad and it opens there, ready to bake.</span></button>`}
  <button class="opt" id="shLink"><b>Send the app link</b>''')
rep('''  $('#shLink').onclick=async()=>{''','''  {const b=$('#shIpad');if(b)b.onclick=async()=>{let u;try{u=await ipadLink(r)}catch(e){msg('Could not make the iPad link.');return}
    try{if(navigator.share){await navigator.share({title:r.title,url:u});return}}catch(e){if(e&&e.name==='AbortError')return}
    try{await navigator.clipboard.writeText(u);msg('Link copied. Paste it into Safari on the iPad, or text it to yourself.')}catch(e){msg('Sharing is not available here.')}}}
  $('#shLink').onclick=async()=>{''')
rep('function shareSheet(id){','''const IPADURL='https://carswellmandy.github.io/test-kitchen-ipad/';
async function ipadLink(r){const o={...r};['id','photo','photos','pdf','paused'].forEach(k=>delete o[k]);
  const st=new Blob([JSON.stringify({v:1,id:r.id,r:o})]).stream().pipeThrough(new CompressionStream('deflate-raw'));
  const b=new Uint8Array(await new Response(st).arrayBuffer());let x='';for(let i=0;i<b.length;i+=8192)x+=String.fromCharCode.apply(null,b.subarray(i,i+8192));
  return IPADURL+'#add='+btoa(x).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'')}
function shareSheet(id){''')
open(out,'w',encoding='utf-8').write(s)
print('ok')
