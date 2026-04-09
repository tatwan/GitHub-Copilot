from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
import hashlib

app = FastAPI()

# ─── Models ────────────────────────────────────────────────────────────────

class User(BaseModel):
    id: int
    username: str
    email: str
    hashed_password: str
    is_active: bool = True
    role: str = "user"

class LoginRequest(BaseModel):
    username: str
    password: str

class UserCreateRequest(BaseModel):
    username: str
    email: str
    password: str

# ─── In-memory store ───────────────────────────────────────────────────────

USER_STORE: dict[int, dict] = {
    1: {
        "id": 1,
        "username": "tarek",
        "email": "tarek@example.com",
        "hashed_password": hashlib.sha256("secret123".encode()).hexdigest(),
        "is_active": True,
        "role": "admin"
    },
    2: {
        "id": 2,
        "username": "alice",
        "email": "alice@example.com",
        "hashed_password": hashlib.sha256("alicepass".encode()).hexdigest(),
        "is_active": True,
        "role": "user"
    }
}

_next_id = 3

# ─── Auth middleware helper ────────────────────────────────────────────────

VALID_TOKENS = {"admin-token-tarek": 1, "user-token-alice": 2}

def get_current_user_id(authorization: Optional[str] = None) -> int:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = authorization.replace("Bearer ", "")
    user_id = VALID_TOKENS.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user_id

# ─── Repository layer (inlined) ────────────────────────────────────────────

def find_user_by_id(user_id: int) -> dict:
    user = USER_STORE.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def find_user_by_username(username: str) -> Optional[dict]:
    for user in USER_STORE.values():
        if user["username"] == username:
            return user
    return None

def save_user(user: dict) -> dict:
    global _next_id
    user["id"] = _next_id
    USER_STORE[_next_id] = user
    _next_id += 1
    return user

# ─── Service layer (inlined) ──────────────────────────────────────────────

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate_user(username: str, password: str) -> dict:
    user = find_user_by_username(username)
    if not user or user["hashed_password"] != hash_password(password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="Account deactivated")
    return user

def create_user(username: str, email: str, password: str) -> dict:
    if find_user_by_username(username):
        raise HTTPException(status_code=409, detail="Username already exists")
    new_user = {
        "username": username,
        "email": email,
        "hashed_password": hash_password(password),
        "is_active": True,
        "role": "user"
    }
    return save_user(new_user)

def deactivate_user_account(user_id: int) -> dict:
    user = find_user_by_id(user_id)
    user["is_active"] = False
    return user

# ─── Controllers / Routes ─────────────────────────────────────────────────

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/auth/login")
def login(request: LoginRequest):
    user = authenticate_user(request.username, request.password)
    return {"message": "Login successful", "user_id": user["id"], "role": user["role"]}

@app.get("/users/{user_id}")
def get_user(user_id: int, authorization: Optional[str] = Header(None)):
    get_current_user_id(authorization)
    return find_user_by_id(user_id)

@app.post("/users")
def create_new_user(request: UserCreateRequest):
    user = create_user(request.username, request.email, request.password)
    return {"message": "User created", "user_id": user["id"]}

@app.delete("/users/{user_id}")
def deactivate_user(user_id: int, authorization: Optional[str] = Header(None)):
    get_current_user_id(authorization)
    user = deactivate_user_account(user_id)
    return {"message": "User deactivated", "user_id": user["id"]}