import secrets
import json
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def encrypt_gcm(data: bytes, aad: dict | None = None) -> tuple[bytes, bytes, bytes]:
    """
    AES-256-GCM con AAD opcional para autenticar metadata.
    AAD: dict con source_id, timestamp, layers, etc.
    Nonce: 96 bits (NIST SP 800-38D).
    Retorna: (ciphertext_con_tag, key, nonce)
    El tag está embebido en ciphertext por AESGCM de cryptography.
    """
    key   = secrets.token_bytes(32)
    nonce = secrets.token_bytes(12)
    aad_bytes = json.dumps(aad, sort_keys=True).encode() if aad else None

    aesgcm = AESGCM(key)
    ct = aesgcm.encrypt(nonce, data, aad_bytes)  # ct incluye tag (últimos 16 bytes)

    return ct, key, nonce


def decrypt_gcm(
    ct: bytes,
    key: bytes,
    nonce: bytes,
    aad: dict | None = None
) -> bytes:
    """
    Descifra AES-256-GCM.
    Lanza InvalidTag si el ciphertext O el AAD fueron alterados.
    """
    aad_bytes = json.dumps(aad, sort_keys=True).encode() if aad else None
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ct, aad_bytes)