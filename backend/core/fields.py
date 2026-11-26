"""Transparent Fernet encryption for sensitive text fields such as OAuth tokens."""
import base64, hashlib
from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.db import models

def _fernet():
    configured=getattr(settings,'DRIVE_TOKEN_ENCRYPTION_KEY','')
    if configured:
        key=configured.encode() if isinstance(configured,str) else configured
    else:
        key=base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode()).digest())
    return Fernet(key)

class EncryptedTextField(models.TextField):
    description='Fernet-encrypted text'
    def get_prep_value(self,value):
        value=super().get_prep_value(value)
        if value in (None,''): return value
        return _fernet().encrypt(str(value).encode()).decode()
    def from_db_value(self,value,expression,connection):
        if value in (None,''): return value
        try: return _fernet().decrypt(value.encode()).decode()
        except InvalidToken as exc: raise ValueError('Could not decrypt stored Drive token. Check DRIVE_TOKEN_ENCRYPTION_KEY.') from exc
