import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.config import settings


class CryptoService:
    def __init__(self, key_b64: str | None = None) -> None:
        raw = base64.b64decode(key_b64 or settings.encryption_key)
        if len(raw) != 32:
            raw = raw.ljust(32, b"\0")[:32]
        self._aesgcm = AESGCM(raw)

    def encrypt(self, plaintext: str) -> str:
        nonce = os.urandom(12)
        ciphertext = self._aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        return base64.b64encode(nonce + ciphertext).decode("ascii")

    def decrypt(self, encrypted: str) -> str:
        data = base64.b64decode(encrypted)
        nonce, ciphertext = data[:12], data[12:]
        return self._aesgcm.decrypt(nonce, ciphertext, None).decode("utf-8")

    @staticmethod
    def mask_api_key(key: str | None) -> str | None:
        if not key:
            return None
        if len(key) <= 4:
            return "****"
        return f"{key[:3]}****{key[-4:]}"


crypto_service = CryptoService()
