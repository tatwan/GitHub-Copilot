from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    id: int
    username: str
    email: str
    hashed_password: str
    is_active: bool = True
    role: str = "user"

# Simulated in-memory user store
USER_STORE: dict[int, User] = {
    1: User(
        id=1,
        username="tarek",
        email="tarek@example.com",
        hashed_password="hashed_secret_123",
        role="admin"
    ),
    2: User(
        id=2,
        username="alice",
        email="alice@example.com",
        hashed_password="hashed_abc_456"
    )
}