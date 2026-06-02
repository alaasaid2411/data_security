import hashlib

from werkzeug.security import check_password_hash, generate_password_hash


# Small helper class responsible for password hashing and verification.
class PasswordHasher:
    # Werkzeug adds a salt and a slow hash method, which is safer than storing
    # plain SHA-256 values. Hashing protects passwords if the database leaks.
    def hash(self, password):
        return generate_password_hash(password)

    def legacy_sha256_hash(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def is_legacy_hash(self, stored_hash):
        return len(stored_hash or "") == 64 and all(
            char in "0123456789abcdef" for char in stored_hash.lower()
        )

    # Supports old Classwork 2 SHA-256 hashes so existing database rows can
    # still log in once, then the service layer upgrades them to Werkzeug.
    def verify(self, password, stored_hash):
        if not stored_hash:
            return False
        if self.is_legacy_hash(stored_hash):
            return self.legacy_sha256_hash(password) == stored_hash
        return check_password_hash(stored_hash, password)
