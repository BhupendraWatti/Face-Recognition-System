from typing import Optional
from cryptography.fernet import Fernet, InvalidToken
import os

from .settings import settings


class Crypto:
    def __init__(self):
        self.enabled = settings.encryption_enabled
        self.cipher: Optional[Fernet] = None
        if self.enabled:
            key_path = settings.encryption_key_path
            if not key_path:
                # default: try project_root/encryption_key.key when running from backend/app
                here = os.path.dirname(os.path.abspath(__file__))
                project_root = os.path.abspath(os.path.join(here, "..", ".."))
                key_path = os.path.join(project_root, "encryption_key.key")
            if os.path.exists(key_path):
                with open(key_path, "rb") as f:
                    key = f.read()
                self.cipher = Fernet(key)
            else:
                # no key available, disable encryption gracefully
                self.enabled = False

    def encrypt(self, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        if not self.enabled or not self.cipher:
            return value
        # ensure str -> bytes
        return self.cipher.encrypt(value.encode()).decode()

    def decrypt(self, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        if not self.enabled or not self.cipher:
            return value
        try:
            return self.cipher.decrypt(value.encode()).decode()
        except (InvalidToken, ValueError, TypeError):
            # Value may already be plaintext or not an encrypted token
            return value


crypto = Crypto()
