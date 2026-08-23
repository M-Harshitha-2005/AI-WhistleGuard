import hashlib
import secrets

def make_reporter_token():
    return secrets.token_urlsafe(18)

def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()

def verify_token(token, token_hash):
    return bool(token and token_hash and secrets.compare_digest(hash_token(token), token_hash))
