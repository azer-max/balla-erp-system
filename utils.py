import hashlib
import random
import string

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    return hash_password(password) == hashed

def generate_serials(quantity):
    return [''.join(random.choices(string.digits, k=12)) for _ in range(quantity)]