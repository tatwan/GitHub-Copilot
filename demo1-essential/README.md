# Demo 1 — Essential Techniques: Live Prompting in Action

**Duration:** ~15 minutes
**Section:** Essential GitHub Copilot Techniques
**Goal:** Walk through the progression from poor to great prompting using inline completion, Ask mode, `/fix`, `/tests`, and Plan Mode — all on a realistic Python scenario.

---

## 🎯 What This Demo Is About

Most developers use GitHub Copilot like autocomplete — they type a vague comment and hope for the best. This demo is about breaking that habit.

The quality of Copilot's output is almost entirely determined by the quality of your input. A vague prompt produces a generic suggestion. A specific, context-rich prompt produces production-grade code. This is not magic — it's a learnable, repeatable skill.

In this demo, you'll work through five techniques that together define **the professional prompting workflow**:

| Technique | What It Is | Why It Matters |
|---|---|---|
| **Inline Completion** | Ghost-text suggestions triggered as you type | Your everyday interaction — the quality gap between vague and specific is most visible here |
| **Ask mode + `#file`** | Conversational prompting with scoped context | Copilot's answers are only as good as the context you give it — `#file` anchors it to your actual code |
| **`/fix`** | Targeted bug repair on a selection | Fast, surgical — eliminates the "scan the whole file" reflex |
| **`/tests`** | Auto-generate unit tests for selected code | Surfaces edge cases you'd otherwise miss; works best after `/fix` so tests cover the corrected logic |
| **Plan Mode** | Agent designs a multi-step plan *before* writing code | The bridge between chat mode and full agent execution — keeps you in control of the architecture |

### The Core Idea: Prompt Quality = Output Quality

Think of GitHub Copilot as a very capable junior developer who can only work with what you tell them. If you say *"add a function"*, you'll get something generic. If you say *"add a function that retrieves all active users sorted by username ascending, using the USER_STORE dict from user_model.py"*, you get exactly what you need.

This demo uses a realistic Python user authentication module — the kind of code you'd find in any backend service — to make the contrast concrete and immediately applicable.

---

## ⚠️ VSCode Workspace Setup

**Open `demo1-essential/` as its own VSCode workspace** — not the parent `demo/` folder.

```bash
code "/path/to/demo/demo1-essential"
```

> **Why this matters:** `user_service.py` uses `from user_model import ...` — Python resolves this relative to the workspace root. If you open a parent folder, the import will fail. Additionally, any `copilot-instructions.md` you add later must sit at the root to be picked up by Copilot automatically.

---

## Files You Need

Create the following project folder:

```
demo1-essential/
├── user_service.py         ← main file (with a planted bug)
├── user_model.py           ← model file (for context demo)
└── errors.py               ← custom error classes
```

------

## `errors.py`

```python
class AppError(Exception):
    """Base application error."""
    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code
        super().__init__(self.message)

class AuthError(AppError):
    """Raised when authentication fails."""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, code=401)

class NotFoundError(AppError):
    """Raised when a resource is not found."""
    def __init__(self, resource: str):
        super().__init__(f"{resource} not found", code=404)
```

------

# `user_model.py`

```python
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
```

------

## `user_service.py` *(contains a planted bug)*

```python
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
```


## Step-by-Step Guide

## ▶ Step 1 — Inline Completion

**What to do:**

1. Open `user_service.py`

2. At the bottom of the file, start typing a new function:

   ```python
   def get_active_users
   ```
   
3. Pause — let Copilot ghost-suggest the completion. Press **Tab** to accept.

4. Now try a vague comment first to see the difference in suggestion quality:

   ```python
   # get users
   ```
   
   Then replace it with a descriptive comment:
   
   ```python
   # get all active users sorted by username ascending
   ```

**Key takeaway:** Notice how naming and intent in your comment directly changes the quality of the suggestion. Specific language = specific output.

------

## ▶ Step 2 — Ask Mode with `#file` Context

**What to do:**

1. Open Copilot Chat, switch to **Ask** mode

2. First ask **without** file context:

   ```
   Explain the authenticate function
   ```
   
3. Then ask **with** context:

   ```
   Explain the authenticate function #file:user_service.py #file:user_model.py
   ```

**Key takeaway:** Same question — completely different answer. The first gives a generic description. The second gives an explanation grounded in your actual `User` model and `USER_STORE`. This is what `#file` context does.

------

## ▶ Step 3 — `/fix` a Planted Bug

**What to do:**

1. In `user_service.py`, **highlight** the `authenticate` function

2. In Copilot Chat, type:

   ```
   /fix
   ```
   
3. Let Copilot identify and propose the fix (it should catch that `password` should be `hash_password(password)`)

4. Accept the fix

**Key takeaway:** Highlight first — this scopes Copilot to exactly what you want fixed, not the whole file. `/fix` is surgical, not a rewrite.

------

## ▶ Step 4 — `/tests` + Edge Case Follow-Up

**What to do:**

1. Highlight the `authenticate` function (post-fix)

2. In Copilot Chat, type:

   ```
   /tests
   ```
   
3. Review the generated tests, then follow up with:

   ```
   Add edge cases for: deactivated user, empty username, empty password, and wrong password format
   ```

**Key takeaway:** Notice the two-pass pattern — let Copilot generate the happy-path tests first, then prompt specifically for edge cases. This mirrors a 3-pass iteration model.

------

## ▶ Step 5 — Plan Mode

**What to do:**

1. In Copilot Chat, switch mode to **Plan** using the agents dropdown

2. Enter this prompt:

   ```
   Add a login_attempt_tracker to the authenticate function.
   It should track failed login attempts per username, and lock
   the account after 5 consecutive failures.
   ```
   
3. **Do not press Start Implementation yet** — observe how Copilot asks clarifying questions before writing any code

4. Answer one or two questions, then review the generated plan

5. Find a step in the plan and **edit it manually** (e.g., change the lockout threshold from 5 to 3)

6. Click **Start Implementation** and watch it execute

**Key takeaway:** Plan Mode is your design checkpoint. You review the architecture *before* any file is touched. This is especially important in regulated environments — you are always in control.

------

## ✅ What you just covered

| Technique                                | Demonstrated |
| :--------------------------------------- | :----------- |
| Inline completion & naming impact        | ✅ Step 1     |
| Ask mode + `#file` context scoping       | ✅ Step 2     |
| `/fix` with selection                    | ✅ Step 3     |
| `/tests` + follow-up edge case prompting | ✅ Step 4     |
| Plan Mode with clarifying questions      | ✅ Step 5     |
