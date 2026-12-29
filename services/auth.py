import hashlib, hmac, json, secrets
from pathlib import Path
from repositories.data import create_user, user_by_id

SESSION = Path(".session.json")

def _hash(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()

def _verify(password, stored):
    salt = bytes.fromhex(stored.split("$", 1)[0])
    return hmac.compare_digest(_hash(password, salt), stored)

def register(username, email, password):
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters")
    return create_user(username, email, _hash(password))

def login(user_id, password):
    user = user_by_id(user_id)
    if not user or not _verify(password, user["password_hash"]):
        raise ValueError("Invalid user ID or password")
    SESSION.write_text(json.dumps({"user_id": user_id}), encoding="utf-8")
    return user

def current_user_id():
    if not SESSION.exists():
        raise RuntimeError("Please login first: --login USER_ID --password PASSWORD")
    return int(json.loads(SESSION.read_text())["user_id"])
