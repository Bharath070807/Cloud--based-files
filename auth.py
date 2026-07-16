"""
auth.py
User Authentication module (Module 1).
Handles registration, login, and secure password hashing (PBKDF2-HMAC-SHA256).
"""

import hashlib
import os
import re
import secrets

import database
from config import PBKDF2_ITERATIONS, SALT_BYTES

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _hash_password(password: str, salt: str) -> str:
    """Derive a secure hash for the given password + salt."""
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        PBKDF2_ITERATIONS,
    )
    return dk.hex()


def _generate_salt() -> str:
    return secrets.token_hex(SALT_BYTES)


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email))


def register_user(name: str, email: str, password: str):
    """
    Register a new user.
    Returns (success: bool, message: str)
    """
    if not name or not email or not password:
        return False, "All fields are required."

    if not is_valid_email(email):
        return False, "Please enter a valid email address."

    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    if database.get_user_by_email(email):
        return False, "An account with this email already exists."

    salt = _generate_salt()
    password_hash = _hash_password(password, salt)
    user_id = database.create_user(name, email, password_hash, salt)
    database.log_activity(user_id, "REGISTER", f"New account created for {email}")
    return True, "Account created successfully. You can now log in."


def login_user(email: str, password: str):
    """
    Validate login credentials.
    Returns (success: bool, user_dict_or_message)
    """
    user = database.get_user_by_email(email)
    if not user:
        return False, "No account found with this email."

    expected_hash = _hash_password(password, user["Salt"])
    if not secrets.compare_digest(expected_hash, user["Password"]):
        return False, "Incorrect password."

    database.log_activity(user["UserID"], "LOGIN", "User logged in")
    return True, dict(user)
