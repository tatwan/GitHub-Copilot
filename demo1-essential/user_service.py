import hashlib
from user_model import User, USER_STORE
from errors import AuthError, NotFoundError


def hash_password(password: str) -> str:
    """Hash a plaintext password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def get_user_by_id(user_id: int) -> User:
    """Retrieve a user by their ID."""
    user = USER_STORE.get(user_id)
    if not user:
        raise NotFoundError("User")
    return user


def authenticate(username: str, password: str) -> User:
    """
    Authenticate a user by username and password.
    Returns the User object on success.
    Raises AuthError on failure.

    🐛 PLANTED BUG: The comparison uses `password` directly
    instead of `hash_password(password)`, so no real user
    will ever authenticate successfully.
    """
    for user in USER_STORE.values():
        if user.username == username and user.hashed_password == password:
            if not user.is_active:
                raise AuthError("Account is deactivated")
            return user
    raise AuthError()


def deactivate_user(user_id: int) -> None:
    """Deactivate a user account by ID."""
    user = get_user_by_id(user_id)
    user.is_active = False