"""
Encryption Utilities
===================
Shared encryption/decryption functions for API keys.
"""

import os
import logging
from cryptography.fernet import Fernet

logger = logging.getLogger(__name__)

_cipher_suite = None


def _get_cipher_suite() -> Fernet:
    """
    Build the Fernet cipher from API_KEY_ENCRYPTION_KEY.

    Outside development a missing key is an error: generating one at runtime
    makes every previously stored key undecryptable after a restart.
    """
    global _cipher_suite
    if _cipher_suite is not None:
        return _cipher_suite

    key = os.environ.get('API_KEY_ENCRYPTION_KEY')
    if not key:
        if os.environ.get('FLASK_ENV', 'production').lower() not in ('development', 'dev', 'local'):
            raise RuntimeError(
                "API_KEY_ENCRYPTION_KEY is not set. Generate one with: python -c "
                "\"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\""
            )
        key = Fernet.generate_key().decode()
        logger.warning(
            "Using an ephemeral encryption key for development. "
            "Stored API keys will not be decryptable after a restart."
        )

    _cipher_suite = Fernet(key.encode() if isinstance(key, str) else key)
    return _cipher_suite


def encrypt_api_key(api_key: str) -> str:
    """Encrypt API key for secure storage."""
    return _get_cipher_suite().encrypt(api_key.encode()).decode()


def decrypt_api_key(encrypted_key: str) -> str:
    """Decrypt API key for use."""
    return _get_cipher_suite().decrypt(encrypted_key.encode()).decode()
