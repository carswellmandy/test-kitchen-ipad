import json, os, sys, base64, secrets, datetime, gzip, hashlib
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Usage: build.py RAW_DIR APP_INDEX SHIM REPO_DIR PASSCODE [--force]
# Compares the live data with what is already published in REPO_DIR (by content, not by time), so a recipe saved
# while an earlier run was going is always caught by the next one. Writes only what changed:
#   box.bin (recipes etc), pics.bin (photos), index.html (the app), version.json (what open iPads poll).
raw, app, shim, out, pw = sys.argv[1:6]
force = '--force' in sys.argv
ITER = 300000
e = lambda b: base64.b64encode(b).decode()
P = lambda n: os.path.join(out, n)

def ts(s):
    try:
        return int(datetime.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() * 1000)
    except Exception:
        return 0

def derive(salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw.encode())

def read_bin(name):
    """(contents, salt, key) of a published file, or (None, None, None) if it is not there. A wrong passcode raises."""
    if not os.path.exists(P(name)):
        return None, None, None
    j = json.load(open(P(name)))
    salt = base64.b64decode(j['salt']); key = derive(salt)
    pt = AESGCM(key).decrypt(base64.b64decode(j['iv']), base64.b64decode(j['ct']), None)
    return json.loads(gzip.decompress(pt)), salt, key

def write_bin(name, obj):
    iv = secrets.token_bytes(12)
    pt = gzip.compress(json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode(), 9)
    json.dump({'salt': e(SALT), 'iv': e(iv), 'iter': ITER, 'ct': e(AESGCM(KEY).encrypt(iv, pt, None))}, open(P(name), 'w'))

def meaning(db):
    """The data without housekeeping that should not cause an update by itself."""
    r = {}
    for k, v in db.items():
        if k in ('settings/timers', 'settings/seen'):
            continue
        d = v['d']
        r[k] = {x: y for x, y in d.items() if x not in ('touched', 'backupAt')} if isinstance(d, dict) else d
    return r

db = {}; pics = {}
for col in ['recipes', 'bakes', 'settings', 'pics', 'shelf']:
    for line in open(os.path.join(raw, col + '.jsonl'), encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        o = json.loads(line)
        if 'id' not in o or 'data' not in o:
            sys.exit('STOP: ' + col + ' has a line without an id or data (too large to export?). Nothing written.')
        (pics if col == 'pics' else db)[col + '/' + o['id']] = {'d': o['data'], 't': ts(o.get('updatedAt', ''))}

old, SALT, KEY = read_bin('box.bin')
oldpics, _, _ = read_bin('pics.bin')
if KEY is None:
    SALT = secrets.token_bytes(16); KEY = derive(SALT)
rec = lambda d: {k: v['d'].get('title', k) for k, v in d.items() if k.startswith('recipes/')}
new_r, old_r = rec(db), rec(old['db']) if old else {}
if old and not force and (len(new_r) < len(old_r) - 5 or len(pics) < len(oldpics['db']) - 5):
    sys.exit(f'STOP: only {len(new_r)} recipes and {len(pics)} photos, was {len(old_r)} and {len(oldpics["db"])}. Nothing written.')
ver = json.load(open(P('version.json'))) if os.path.exists(P('version.json')) else {}
now = int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000)
changed = []

s = open(app, encoding='utf-8').read()
sh = open(shim, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)

# shim goes right after <body>, before any app script
rep('</head><body>', '</head><body>' + sh)
rep('<meta name="viewport" content="width=device-width,initial-scale=1">',
    '<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="apple-mobile-web-app-title" content="Alex TK"><link rel="apple-touch-icon" sizes="180x180" href="art/apple-touch-icon.png"><link rel="icon" type="image/png" href="art/apple-touch-icon.png">')
note = ("`<h2>Add recipes</h2><p>Add new recipes and use Ask from your phone. They show up here by themselves, usually within the hour.</p>"
        "<p class=\"small mute\">Last update: ${new Date(window.__IPAD.at||Date.now()).toLocaleString(undefined,{month:'long',day:'numeric',hour:'numeric',minute:'2-digit'})}</p>"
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
    "<p>Log each bake on your phone with notes, photos and what you'd tweak. It shows up here within the hour. Every few months")
soft(" at the top of home has more settings. Pick your colors, choose how recipe pages open, and download the whole recipe book as a PDF.",
    " at the top of home has more settings. Change colors and the rest on your phone, and this iPad follows within the hour.")
soft("${go('set','Open settings',()=>{goHome();setSheet()}).replace('class=\"tgo\"','class=\"tgo tgo2\"')}", "")
soft("Everything else catches up overnight.", "Everything else shows up by itself, usually within the hour.")
code = hashlib.sha256(s.encode()).hexdigest()[:12]
s = s.replace('__CODE__', code)
if not old or meaning(old['db']) != meaning(db):
    changed.append('recipes and notes')
    added = [new_r[k] for k in new_r if k not in old_r]
    if old and added: print('NEW RECIPES:', '; '.join(added))
if not oldpics or {k: v['d'] for k, v in oldpics['db'].items()} != {k: v['d'] for k, v in pics.items()}:
    changed.append('photos')
if ver.get('code') != code or not os.path.exists(P('index.html')):
    changed.append('app')
if not changed:
    print('NO CHANGES'); sys.exit(0)
if 'photos' in changed:
    write_bin('pics.bin', {'db': pics, 'at': now}); ver['pics'] = now
write_bin('box.bin', {'db': db, 'at': now}); ver['at'] = now
if 'app' in changed:
    open(P('index.html'), 'w', encoding='utf-8').write(s); ver['code'] = code
json.dump(ver, open(P('version.json'), 'w'))
print('CHANGED:', ', '.join(changed), '|', len(new_r), 'recipes,', len(pics), 'photos')
