# usage: encrypt_video.py in.mp4 out.bin CODE
# out.bin = salt(16) | iv(12) | AES-256-GCM(ciphertext+tag); key = PBKDF2-SHA256(norm(code), salt, ITER)
import sys, re, secrets
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
src, dst, code = sys.argv[1:4]
ITER = 300000
norm = re.sub(r'[^a-z0-9]', '', code.lower())
salt, iv = secrets.token_bytes(16), secrets.token_bytes(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(norm.encode())
ct = AESGCM(key).encrypt(iv, open(src, 'rb').read(), None)
open(dst, 'wb').write(salt + iv + ct)
print('wrote', dst, len(ct) + 28, 'bytes; code normalized to', norm)
