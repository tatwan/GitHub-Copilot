# Demo 3 — Agent Mode: Refactor a Monolith to Modular Architecture

**Duration:** ~12 minutes
**Section:** Agent Mode for Complex Tasks
**Goal:** Open a single-file Express-style Python API, use Plan Mode to design the refactor, manually edit a plan step to practice human co-authorship, approve and watch Agent Mode execute autonomously — including a self-healing broken import loop. End with green tests and a clean new file tree.

---

## 🎯 What This Demo Is About

Demos 1 and 2 were about **prompting** — giving Copilot better instructions for single tasks. This demo introduces a fundamentally different mode of working: **Agent Mode**.

### What Is Agent Mode?

Agent Mode is not a chat session. It's a **multi-step autonomous execution loop**. When you give Copilot an agent-mode task, it:

1. **Plans** — breaks the task into steps (and can ask clarifying questions before starting)
2. **Executes** — writes code, creates files, moves things around
3. **Verifies** — runs tests, reads the output
4. **Self-corrects** — if something breaks, it diagnoses the error and retries automatically

The key difference from Ask/Edit mode: **you don't review every line before it's written.** You review the *plan*, approve it, then let the agent execute. This is a different mental model — more like being a tech lead reviewing a junior engineer's work than writing code yourself.

### Why Refactoring Is the Perfect First Agent Demo

Refactoring is an ideal agent task for three reasons:

- **The goal is verifiable** — tests pass or they don't. There's no ambiguity about success.
- **The scope is bounded** — you know what files exist, what the public API is, what behavior must be preserved.
- **The work is tedious** — splitting a 139-line monolith into 6 properly layered files is exactly the kind of repetitive structural work that's error-prone for humans and trivial for an agent.

What would take a developer 2–4 hours (carefully extracting models, repositories, services, controllers, fixing all the import chains) happens in under 5 minutes — with a verifiable green test suite at the end.

### Plan Mode: Why You Stay in Control

Before the agent writes a single line of code, **Plan Mode** shows you the full execution plan and lets you edit it. This is your architectural checkpoint. You read the plan, adjust any step that doesn't match your intent, and *then* click Start.

This is especially important in enterprise environments where you can't have an AI silently rewriting production structure without review. Plan Mode makes Agent Mode safe for regulated, high-stakes codebases.

### What You'll See: The Agentic Self-Healing Loop

During this demo, the agent will deliberately hit an error — a broken import in `test_app.py` that still references `from app import app` after `app.py` is gone. Watch what happens next: the agent reads the error output, identifies the cause, applies the fix, and re-runs the tests. No human intervention. This is the **agentic loop** in action.

---

## ⚠️ VSCode Workspace Setup

**Open `demo3-refactor/` as its own VSCode workspace** — not the parent `demo/` folder.

```bash
code "/path/to/demo/demo3-refactor"
```

> **Why this matters:** pytest discovers tests relative to the workspace root. The FastAPI `TestClient` import in `tests/test_app.py` also resolves correctly only when `demo3-refactor/` is the root. Opening a parent folder will cause test discovery and module import failures.

---

## Starting File Structure

```
demo3-refactor/
├── app.py               ← single monolith file (everything in one place)
├── requirements.txt
└── tests/
    └── test_app.py      ← existing tests (must stay green after refactor)
```

## Target Structure After Refactor (Agent builds this)

```
demo3-refactor/
├── main.py
├── controllers/
│   └── user_controller.py
├── services/
│   └── user_service.py
├── repositories/
│   └── user_repository.py
├── middleware/
│   └── auth.py
├── models/
│   └── user.py
├── errors.py
└── tests/
    └── test_app.py      ← unchanged, still passes
```

------

## 📄 `requirements.txt`

```
fastapi
uvicorn
pydantic
pytest
httpx
```

------

## 📄 `app.py` *(the monolith — everything in one file)*

```python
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
```

------

## 📄 `tests/test_app.py`

```python
from fastapi.testclient import TestClient
from app import app   # ← Agent will need to fix this import after refactor

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_login_success():
    response = client.post("/auth/login", json={
        "username": "tarek",
        "password": "secret123"
    })
    assert response.status_code == 200
    assert response.json()["role"] == "admin"

def test_login_wrong_password():
    response = client.post("/auth/login", json={
        "username": "tarek",
        "password": "wrongpass"
    })
    assert response.status_code == 401

def test_get_user_authorized():
    response = client.get("/users/1", headers={
        "Authorization": "Bearer admin-token-tarek"
    })
    assert response.status_code == 200
    assert response.json()["username"] == "tarek"

def test_get_user_unauthorized():
    response = client.get("/users/1")
    assert response.status_code == 401

def test_create_user():
    response = client.post("/users", json={
        "username": "bob",
        "email": "bob@example.com",
        "password": "bobpass"
    })
    assert response.status_code == 200
    assert "user_id" in response.json()

def test_deactivate_user():
    response = client.delete("/users/2", headers={
        "Authorization": "Bearer admin-token-tarek"
    })
    assert response.status_code == 200
    assert response.json()["user_id"] == 2
```


## Step-by-Step Guide

## ▶ Step 1 — Explore the Monolith (1 min)

**What to do:**

1. Open `app.py` — scroll through it slowly
2. Notice that models, auth, repository logic, business logic, and routes are **all in one file**

**Key takeaway:** This is a classic monolith. It works. Tests pass. But it's unmaintainable at scale — no separation of concerns, impossible to test layers independently, and every developer is editing the same file.

------

## ▶ Step 2 — Switch to Plan Mode (3 min)

**What to do:**

1. Open Copilot Chat, switch to **Plan** mode from the dropdown
2. Enter this prompt:

```
Refactor app.py into a modular FastAPI structure with the following layers:
- controllers/ for route handlers
- services/ for business logic
- repositories/ for data access
- middleware/ for auth
- models/ for Pydantic models

Follow conventions in .github/copilot-instructions.md.
Keep ALL existing behavior. Do not change any public API contracts.
All tests in tests/test_app.py must pass after the refactor.
Entry point should be main.py.
```

3. Copilot will ask clarifying questions — answer them:
   - *Should I keep the in-memory store or switch to a real DB?* → Keep in-memory for now
   - *Should tests import from main.py or from the app object directly?* → Import from main.py

**Key takeaway:** Plan Mode forces Copilot to ask these questions *before* touching any file. This is the design checkpoint — the moment where you stay in control.

------

## ▶ Step 3 — Review & Edit the Plan (2 min)

**What to do:**

1. Review the generated step-by-step plan

2. Find the step that says something like *"Update test imports"* and **manually edit it** to read:

   > *"Update test_app.py to import `app` from `main.py` instead of `app.py`, and verify no other test logic changes"*

3. Note the edit you just made

**Key takeaway:** You just co-authored this plan. Copilot proposed it, you refined one step to be more specific. This is the human-AI collaboration model — you are the architect, Copilot is the engineer executing your blueprint.

------

## ▶ Step 4 — Approve & Watch Agent Execute (4 min)

**What to do:**

1. Click **Start Implementation**
2. Watch Agent Mode work through the plan step by step:
   - Creates the folder structure
   - Extracts models into `models/user.py`
   - Extracts repository functions into `repositories/user_repository.py`
   - Extracts service functions into `services/user_service.py`
   - Extracts auth into `middleware/auth.py`
   - Extracts routes into `controllers/user_controller.py`
   - Creates `main.py` and wires everything together
   - **Hits a broken import** — `test_app.py` still references `from app import app`
3. Watch the self-healing loop: Agent detects the error, fixes the import in `test_app.py`, re-runs

**Key takeaway:** It hit a broken import, read the error output, diagnosed the cause, applied the fix, and re-ran the tests — no human intervention. This is the agentic loop in action.

------

## ▶ Step 5 — Green Tests + New File Tree (2 min)

**What to do:**

1. Check the terminal — all 7 tests should be passing ✅
2. Review the new file tree in the VSCode explorer sidebar
3. Open `main.py` and `services/user_service.py` side by side — observe the clean separation

**Key takeaway:** Same behavior. Zero test changes to logic. But now every layer is independently testable, every file has a single responsibility, and the codebase is ready to scale. Agent Mode did in 4 minutes what would take a developer half a day.

------

## ✅ What you just covered

| Technique                                       | Demonstrated |
| :---------------------------------------------- | :----------- |
| Plan Mode clarifying questions before execution | ✅ Step 2     |
| Human co-authorship — editing a plan step       | ✅ Step 3     |
| Agent Mode autonomous multi-file execution      | ✅ Step 4     |
| Self-healing broken import loop                 | ✅ Step 4     |
| Green tests confirming zero behavior change     | ✅ Step 5     |
