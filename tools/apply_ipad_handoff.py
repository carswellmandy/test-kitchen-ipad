import sys
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
# link: optional keep paused + timers
rep("async function ipadLink(rs){const list=rs.filter(Boolean).map(r=>{const o={...r};['id','photo','photos','pdf','paused'].forEach(k=>delete o[k]);return {id:r.id,r:o}});\n  const st=new Blob([JSON.stringify({v:2,list})])",
    "async function ipadLink(rs,ex){ex=ex||{};const list=rs.filter(Boolean).map(r=>{const o={...r};['id','photo','photos','pdf'].concat(ex.keepPaused?[]:['paused']).forEach(k=>delete o[k]);return {id:r.id,r:o}});\n  const st=new Blob([JSON.stringify({v:2,list,timers:ex.timers||undefined})])")
rep("async function sendIpad(rs,msg){let u;try{u=await ipadLink(rs)}",
    "async function sendIpad(rs,msg,ex){let u;try{u=await ipadLink(rs,ex)}")
# cook mode header button
rep('''${pieSvg(Math.min(Math.max(p-1,0),n)+(p>n?0:0),n,52)}<button class="sm" id="cX"''',
    '''${canIpad()&&p<=n?`<button class="sm" id="cIp" aria-label="Send this bake to the iPad" style="padding:0 12px;white-space:nowrap">iPad ↗</button>`:''}${pieSvg(Math.min(Math.max(p-1,0),n)+(p>n?0:0),n,52)}<button class="sm" id="cX"''')
rep("$('#sheet').scrollTop=0;$('#cX').onclick=leave;",
    "$('#sheet').scrollTop=0;$('#cX').onclick=leave;{const b=$('#cIp');if(b)b.onclick=async()=>{const R0=S.recipes[id]||r;const z={p:Math.max(1,Math.min(p,n)),at:Date.now(),scale:f};const R1={...R0,paused:z,next:undefined,touched:Date.now()};await put('recipes/'+id,R1);await sendIpad([{...R1,id}],t=>status(t,6000),{keepPaused:true,timers:TM.length?{list:JSON.parse(JSON.stringify(TM)),at:TMat||Date.now()}:undefined})}}")
# settings: send recent
rep('''<p class="lbl" style="margin-top:20px">Backup</p>''',
'''${canIpad()?(()=>{const n=ipadRecent().length;return `<p class="lbl" style="margin-top:20px">Kitchen iPad</p><p class="small" style="margin:0 0 10px">The kitchen iPad updates every night. To get today's new or changed recipes there now, AirDrop them.</p><button id="ipAll" ${n?'':'disabled'}>${n?`Send today's ${n} recipe${n>1?'s':''} to iPad`:'Nothing new today'}</button><p class="small mute" id="ipAllM"></p>`})():''}<p class="lbl" style="margin-top:20px">Backup</p>''')
rep("$('#bookB').onclick=e=>savePdf('book',null,e.currentTarget);",
    "$('#bookB').onclick=e=>savePdf('book',null,e.currentTarget);{const b=$('#ipAll');if(b)b.onclick=()=>sendIpad(ipadRecent(),t=>{$('#ipAllM').textContent=t},{keepPaused:true,timers:TM.length?{list:JSON.parse(JSON.stringify(TM)),at:TMat||Date.now()}:undefined})}")
rep("function shareSheet(id){","const ipadRecent=()=>Object.values(S.recipes).filter(r=>Math.max(+r.touched||0,+r.updated||0,+r.created||0,+(r.paused&&r.paused.at)||0)>Date.now()-26*3600e3).sort((a,b)=>(+b.touched||0)-(+a.touched||0)).slice(0,20);\nfunction shareSheet(id){")
rep('<b>Send to the old iPad</b>','<b>Send to the kitchen iPad</b>')
open(out,'w',encoding='utf-8').write(s);print('ok')
