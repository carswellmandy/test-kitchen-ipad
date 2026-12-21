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
        "<p class=\"small mute\">Bakes, ratings and notes you save here stay on this iPad.</p>"
        "<button class=\"p\" id=\"mClose\">Got it</button>`")
rep("$('#addBtn').onclick=addSheet;", "$('#addBtn').onclick=window.__IPAD?()=>openM(" + note + "):addSheet;")
rep("if(e)e.onclick=addSheet;", "if(e)e.onclick=()=>$('#addBtn').click();")
rep('r.pdf?`<a href="${blob(r.pdf)}"', 'r.pdf&&!window.__IPAD?`<a href="${blob(r.pdf)}"')
rep('function bakeSheet(id,bid,opt){', 'function bakeSheet(id,bid,opt){if(window.__IPAD){window.__IPAD.roNote();return}')
rep('function markSheet(id){', 'function markSheet(id){if(window.__IPAD){window.__IPAD.roNote();return}')
# Ask needs Claude, which this copy doesn't have: show a note instead of an error (Mandy, Dec 21 2026)
askNote = ("function ipadAskNote(){openM(`<h2>Ask lives on your phone</h2>"
           "<p>Ask needs Claude, so it works in the app on your phone, not on the Kitchen iPad.</p>"
           "<p class=\"small mute\">Found something you like? Open it on your phone and tap Share, then Send to the kitchen iPad.</p>"
           "<button class=\"p\" id=\"mClose\">Got it</button>`)}")
rep('function askSheet(){', askNote + 'function askSheet(){if(window.__IPAD)return ipadAskNote();')
rep('async function runAsk(){', 'async function runAsk(){if(window.__IPAD)return ipadAskNote();')
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
print('docs', len(db), 'payload', len(payload), 'snap', snap_at)
