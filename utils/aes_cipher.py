import base64
from Crypto.Cipher import AES
from Crypto import Random
from hamclassy import settings

BS = 16
pad = lambda s: s + (BS - len(s) % BS) * chr(BS - len(s) % BS)
unpad = lambda s: s[:-ord(s[len(s) - 1:])]


def encrypt(raw):
    raw = pad(raw)
    iv = Random.new().read(AES.block_size)
    cipher = AES.new(settings.AUTHORIZATION_TOKEN_CRYPTO_KEY, AES.MODE_CBC, iv)
    return str(base64.b64encode(iv + cipher.encrypt(raw)), 'utf8')


def decrypt(enc):
    try:
        enc = base64.b64decode(enc)
        iv = enc[:16]
        cipher = AES.new(settings.AUTHORIZATION_TOKEN_CRYPTO_KEY, AES.MODE_CBC, iv)
        return unpad(cipher.decrypt(enc[16:]))
    except:
        return ''
