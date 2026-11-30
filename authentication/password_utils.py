import hashlib
import secrets
import hmac


def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        310000
    )

    return salt + "$" + password_hash.hex()


def verify_password(password, stored_hash):

    salt, original_hash = stored_hash.split("$")

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        310000
    )

    return hmac.compare_digest(
        password_hash.hex(),
        original_hash
    )