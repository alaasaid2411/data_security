import hashlib

# hash the password using SHA-256 
class PasswordHasher:
    def hash(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
