import hashlib
import secrets
import hmac


def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()

    return salt + "$" + password_hash


def verify_password(password, stored_hash):

    if not stored_hash or "$" not in stored_hash:
        return False

    salt, original_hash = stored_hash.split("$", 1)

    input_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()

    return hmac.compare_digest(
        input_hash, original_hash
    )