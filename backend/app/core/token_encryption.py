"""Fernet-based encryption for OAuth tokens at rest."""

import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings
from app.core.exceptions import TokenEncryptionError


def _build_fernet() -> Fernet:
    key_material = settings.google_token_encryption_key or settings.secret_key
    digest = hashlib.sha256(key_material.encode()).digest()
    fernet_key = base64.urlsafe_b64encode(digest)
    return Fernet(fernet_key)


def encrypt_token(plaintext: str) -> str:
    if not plaintext:
        raise TokenEncryptionError("Cannot encrypt empty token")
    return _build_fernet().encrypt(plaintext.encode()).decode()


def decrypt_token(ciphertext: str) -> str:
    if not ciphertext:
        raise TokenEncryptionError("Cannot decrypt empty token")
    try:
        return _build_fernet().decrypt(ciphertext.encode()).decode()
    except InvalidToken as exc:
        raise TokenEncryptionError("Failed to decrypt stored token") from exc
