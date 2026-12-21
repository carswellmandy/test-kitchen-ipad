import sys
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
rep('''${canIpad()&&p<=n?`<button class="sm" id="cIp" aria-label="Send this bake to the iPad" style="padding:0 12px;white-space:nowrap">iPad ↗</button>`:''}''','')
rep('''<button data-cv="all" aria-pressed="${allV}">All steps</button></span></div>`;''',
    '''<button data-cv="all" aria-pressed="${allV}">All steps</button></span>${canIpad()?`<button class="sm cip" id="cIp" aria-label="Send this bake to the kitchen iPad">iPad ↗</button>`:''}</div>`;''')
rep('.cvrow{display:flex;margin:6px 0 0}','.cvrow{display:flex;margin:6px 0 0}.chead .cvrow{gap:8px;align-items:center;flex-wrap:nowrap}@media (max-width:359px){.chead .cvrow{flex-wrap:wrap}}.chead .seg.sm2 button{white-space:nowrap}.chead .cip{height:43px;min-height:43px;font-size:13px;padding:0 14px;white-space:nowrap}')
open(out,'w',encoding='utf-8').write(s);print('ok')
