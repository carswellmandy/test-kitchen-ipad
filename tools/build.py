import json, os, sys, base64, secrets, datetime
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

raw, app, shim, out, pw = sys.argv[1:6]
ITER = 300000

def ts(s):
    try:
        return int(datetime.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() * 1000)
    except Exception:
        return 0

db = {}
for col in ['recipes', 'bakes', 'settings', 'pics', 'shelf']:
    p = os.path.join(raw, col + '.jsonl')
    for line in open(p, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        o = json.loads(line)
        db[col + '/' + o['id']] = {'d': o['data'], 't': ts(o.get('updatedAt', ''))}
snap_at = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M')
payload = json.dumps({'db': db, 'at': snap_at}, ensure_ascii=False, separators=(',', ':')).encode()
salt = secrets.token_bytes(16); iv = secrets.token_bytes(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw.encode())
ct = AESGCM(key).encrypt(iv, payload, None)
e = lambda b: base64.b64encode(b).decode()
os.makedirs(out, exist_ok=True)
json.dump({'salt': e(salt), 'iv': e(iv), 'iter': ITER, 'ct': e(ct)}, open(os.path.join(out, 'data.bin'), 'w'))

s = open(app, encoding='utf-8').read()
sh = open(shim, encoding='utf-8').read().replace('__SNAPAT__', snap_at)

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)

# shim goes right after <body>, before any app script
rep('</head><body>', '</head><body>' + sh)
rep('<meta name="viewport" content="width=device-width,initial-scale=1">',
    '<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="apple-mobile-web-app-title" content="Alex TK"><link rel="apple-touch-icon" sizes="180x180" href="art/apple-touch-icon.png"><link rel="icon" type="image/png" href="art/apple-touch-icon.png">')
note = ("`<h2>Add recipes</h2><p>This iPad has a copy of the recipe box from "
        "${new Date(" + str(int(datetime.datetime.now(datetime.timezone.utc).timestamp()*1000)) + ").toLocaleDateString(undefined,{month:'long',day:'numeric'})}. "
        "Add new recipes and use Ask from your phone. Mandy can refresh this copy so they show up here.</p>"
        "<p class=\"small mute\">Bakes, ratings and notes go in on your phone too.</p>"
        "<button class=\"p\" id=\"mClose\">Got it</button>`")
rep("$('#addBtn').onclick=addSheet;", "$('#addBtn').onclick=window.__IPAD?()=>openM(" + note + "):addSheet;")
rep("if(e)e.onclick=addSheet;", "if(e)e.onclick=()=>$('#addBtn').click();")
rep('r.pdf?`<a href="${blob(r.pdf)}"', 'r.pdf&&!window.__IPAD?`<a href="${blob(r.pdf)}"')
rep('function bakeSheet(id,bid,opt){', 'function bakeSheet(id,bid,opt){if(window.__IPAD){window.__IPAD.roNote();return}')
rep('function markSheet(id){', 'function markSheet(id){if(window.__IPAD){window.__IPAD.roNote();return}')
# Ask needs Claude, which this copy doesn't have: show a note instead of an error (Mandy, Dec 21 2026)
askNote = ("function ipadAskNote(){openM(`<h2>Ask lives on your phone</h2>"
           "<p>Ask needs Claude, so it works in the app on your phone or new iPad, not on the kitchen iPad.</p>"
           "<p class=\"small mute\">Found something you like? Open it on your phone and tap Share, then Send to the kitchen iPad.</p>"
           "<button class=\"p\" id=\"mClose\">Got it</button>`)}")
rep('function askSheet(){', askNote + 'function askSheet(){if(window.__IPAD)return ipadAskNote();')
rep('async function runAsk(){', 'async function runAsk(){if(window.__IPAD)return ipadAskNote();')
# Tour ("What's in the kitchen") on the kitchen iPad: no Ask, no logging, no list, no settings changes here (Dec 21 2026)
# soft: if the tour wording changes in the app, skip that line instead of failing the nightly
def soft(old,new):
    global s
    if s.count(old)==1: s=s.replace(old,new)
    else: print('tour patch skipped:', old[:50])
soft("<p>Add a recipe's ingredients in one tap, check them off at the store, or text the list to someone.</p>${go('list','Open the list',()=>{if(location.hash)location.hash='';S.tab='list';render();scrollTo(0,0)})}",
    "<p>Build it on your phone: add a recipe's ingredients in one tap, check them off at the store, or text the list to someone.</p>")
soft("<p>Log each bake with notes, photos and what you'd tweak. Every few months",
    "<p>Log each bake on your phone with notes, photos and what you'd tweak. It shows up here after the nightly refresh. Every few months")
soft(" at the top of home has more settings. Pick your colors, choose how recipe pages open, and download the whole recipe book as a PDF.",
    " at the top of home has more settings. Change colors and the rest on your phone, and this iPad follows after its nightly refresh.")
soft("${go('set','Open settings',()=>{goHome();setSheet()}).replace('class=\"tgo\"','class=\"tgo tgo2\"')}", "")
# Ask mock stays on the iPad tour, with a note instead of the Try Ask button (Mandy, Dec 21)
soft('${ask?`<div class="tabar" aria-hidden="true"><span>something chocolate for a party</span><b>${ASKI}Ask</b></div><p>Can\'t decide? Type the mood and tap <b>Ask</b>. Claude picks from your own recipes.</p>${go(\'ask\',`${ASKI}Try Ask`,()=>{goHome();askSheet()})}`:\'\'}', '<div class="tabar" aria-hidden="true"><span>something chocolate for a party</span><b>${ASKI}Ask</b></div><p>Can\'t decide? Type the mood and tap <b>Ask</b>. Claude picks from your own recipes.</p><p class="tasknote"><b>Ask works on your phone or new iPad, not on this one.</b></p>')
IPAD_SLIDE = (
  "sl.push(`<small>THE KITCHEN IPAD</small><h2>What's different here.</h2>"
  "<div class=\"tdiff\"><div><b>Right here</b><span>Every recipe</span><span>Let's bake + timers</span><span>Pause and pick up</span><span>Grams + conversions</span><span>Up next</span><span>The apple chart</span></div>"
  "<div><b>Phone or new iPad</b><span>Ask</span><span>Adding recipes</span><span>Logging bakes</span><span>Ratings + notes</span><span>Shopping list</span><span>Colors + settings</span></div></div>"
  "<p><b>Get a recipe here:</b> on your phone or new iPad, tap <b>Send to iPad</b> right after you add one, or <b>iPad ↗</b> in Let's bake to pick up at the same step, timers and all. "
  "Then pick this iPad in AirDrop. Everything else catches up overnight.</p>`);\n  ")
soft("/* 11 · finale */", "/* iPad: what's different */\n  " + IPAD_SLIDE + "/* 11 · finale */")
soft('</head><body>', '<style>.tasknote{margin-top:6px;padding:8px 14px;border-radius:12px;background:color-mix(in srgb,currentColor 12%,transparent)}.tdiff{display:grid;grid-template-columns:1fr 1fr;gap:10px;width:100%;max-width:420px;margin:8px auto}.tdiff>div{background:color-mix(in srgb,currentColor 9%,transparent);border-radius:14px;padding:10px 12px;display:flex;flex-direction:column;gap:3px;text-align:left;font-size:.86rem}.tdiff b{font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;opacity:.8;margin-bottom:2px}</style></head><body>')
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
print('docs', len(db), 'payload', len(payload), 'snap', snap_at)
