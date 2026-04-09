# Demo 2 — Meta-Prompting: Build a Reusable Secure-Review Prompt File

**Duration:** ~10 minutes
**Section:** Meta-Prompting for Better Results
**Goal:** Use Copilot to write a *better prompt*, save it as a reusable `.prompt.md` file, invoke it with a `#file` reference, and set up `copilot-instructions.md` so every future session is context-aware automatically.

---

## 🎯 What This Demo Is About

Most people think prompting is about finding the right words. **Meta-prompting** is about using AI to find those words *for you*.

The problem with writing prompts yourself is that you don't know what you don't know. You write "review this file for security issues" and Copilot does a generic review — because your prompt is generic. You didn't specify the language, the framework, the OWASP categories to focus on, the output format, or the severity scale. Copilot had no way to know.

Meta-prompting flips this: instead of writing the prompt yourself, you ask Copilot to help you design the best possible prompt for a task — by asking clarifying questions first. It surfaces the ambiguity before you waste time on a bad interaction.

### Why This Matters at Scale

A security review requires senior engineering knowledge. Not everyone on a team has it. But a well-crafted **prompt file** (`.prompt.md`) can encode that knowledge once — and make it available to every developer, every time, with a single slash command.

This is the real power of this demo: you're not just getting a better Copilot answer — you're building a **reusable team asset** that scales senior knowledge across the entire organization.

### The Three Layers of Context in This Demo

| Layer | File | Effect |
|---|---|---|
| **Always-on baseline** | `.github/copilot-instructions.md` | Copilot reads this in every session — your team's standards applied automatically |
| **Task-specific prompt** | `.github/prompts/secure-review.prompt.md` | Invoked on demand via `/secure-review` — structured, reusable, shareable |
| **Runtime file context** | `#file:payments_controller.py` in chat | Scopes the prompt to the specific file being reviewed |

These three layers, combined, give you the behavior of a senior engineer running a structured review — consistently, with one command.

---

## ⚠️ VSCode Workspace Setup

**Open `demo2-meta-prompting/` as its own VSCode workspace** — not the parent `demo/` folder.

```bash
code "/path/to/demo/demo2-meta-prompting"
```

> **Why this matters:** `.github/copilot-instructions.md` is only picked up by Copilot when it lives at the **workspace root**. If you open a parent folder, the always-on instructions won't load, and Step 1 of this demo (where Copilot answers "pytest" without being asked) won't work correctly.

---

## Files You Need

Create the following structure:

```
demo2-meta-prompting/
├── .github/
│   ├── copilot-instructions.md        ← always-on baseline context
│   └── prompts/
│       └── secure-review.prompt.md   ← reusable prompt file (built in this demo)
├── payments_controller.py             ← target file for the review
└── errors.py                          ← same file from Demo 1
```

------

## `errors.py`

*(same file from Demo 1 — copy it over)*

------

## `.github/copilot-instructions.md`

```
# Copilot Instructions

## Stack
- Python 3.12, FastAPI, SQLAlchemy 2.0, Redis
- pytest for testing, Pydantic v2 for validation

## Code Style
- All functions must have type hints and docstrings
- Raise typed errors from `errors.py` — never raise plain `Exception`
- Prefer functional patterns; avoid mutable global state

## Security
- Never log raw passwords, tokens, or card numbers
- All endpoints require authentication middleware
- Validate all inputs with Pydantic before any DB operation
- Use parameterized queries — no raw SQL string formatting

## Testing
- Minimum 80% coverage
- Every new function needs a unit test
- Use fixtures from `tests/factories.py`
```

------

## `payments_controller.py` *(intentionally has security issues)*

```python
import sqlite3
import logging
from errors import AppError

logger = logging.getLogger(__name__)

# 🐛 SECURITY ISSUES PLANTED IN THIS FILE:
# 1. Raw SQL string formatting (SQL injection risk)
# 2. Logging sensitive card data
# 3. No input validation
# 4. Bare except swallowing all errors
# 5. Hardcoded secret key


SECRET_KEY = "super_secret_key_1234"   # ← hardcoded secret


def get_payment(user_id: int, card_number: str):
    """Fetch payment record for a user."""

    # 🐛 SQL Injection: string formatting instead of parameterized query
    query = f"SELECT * FROM payments WHERE user_id = {user_id} AND card = '{card_number}'"

    conn = sqlite3.connect("payments.db")
    cursor = conn.cursor()
    cursor.execute(query)
    result = cursor.fetchone()
    conn.close()

    # 🐛 Logging sensitive card data
    logger.info(f"Fetched payment for user {user_id}, card: {card_number}")

    return result


def process_payment(user_id: int, amount: float, card_number: str):
    """Process a payment transaction."""

    # 🐛 No input validation — amount could be negative or zero
    conn = sqlite3.connect("payments.db")
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO payments (user_id, amount, card) VALUES (?, ?, ?)",
            (user_id, amount, card_number)
        )
        conn.commit()
    except:
        # 🐛 Bare except — swallows all errors silently
        pass
    finally:
        conn.close()

    return {"status": "processed"}


def refund_payment(payment_id: int):
    """Issue a refund for a payment."""

    # 🐛 No auth check — any caller can trigger a refund
    conn = sqlite3.connect("payments.db")
    cursor = conn.cursor()
    cursor.execute(f"UPDATE payments SET refunded = 1 WHERE id = {payment_id}")
    conn.commit()
    conn.close()

    return {"status": "refunded"}
```

## Step-by-Step Guide

## ▶ Step 1 — See `copilot-instructions.md` in Action (1 min)

**What to do:**

1. Open `.github/copilot-instructions.md` in the editor and read through it

2. Open Copilot Chat (Ask mode) and type:

   ```
   What testing framework should I use for this project?
   ```
   
3. Copilot will answer **pytest** — without you mentioning it

**Key takeaway:** You never mentioned pytest in the question. Copilot read the instructions file automatically and applied it. This file is included in *every* interaction in this repo — write your standards once, and Copilot follows them from that point on.

------

## ▶ Step 2 — Meta-Prompt Live (3 min)

**What to do:**

1. In Copilot Chat (Ask mode), type this meta-prompt:

   ```
   I want to review a Python REST API controller for OWASP Top 10
   vulnerabilities. Before writing a prompt, ask me clarifying
   questions so you can produce the best possible prompt for this task.
   ```
   
2. **Let Copilot ask its questions** — answer them:

   - *Language/framework?* → Python, FastAPI
   - *Output format?* → Numbered list of findings, severity label, fix recommendation
   - *Scope?* → OWASP Top 10 only, no style issues
   - *Examples?* → Flag SQL injection, hardcoded secrets, missing auth

**Key takeaway:** This is meta-prompting — using Copilot to write the prompt *for* you. Notice it asked questions you hadn't thought about. That's the value: it surfaces ambiguity before you waste time on a bad prompt.

------

## ▶ Step 3 — Compare Raw vs. Meta-Generated Prompt (1 min)

Compare these two side-by-side:

**❌ Raw prompt (what most people type):**

```
Review this file for security issues.
```

**✅ Meta-generated prompt (what Copilot produced):**

```
Goal: Review the selected Python FastAPI controller for OWASP Top 10
vulnerabilities only — ignore style and performance issues.

Context: Python 3.12, FastAPI, SQLAlchemy. Errors must use typed
classes from errors.py. No raw SQL string formatting allowed per
our coding standards.

Constraints: Do not suggest architectural changes. Focus only on
exploitable security issues in the selected code.

Output: Numbered list of findings. Each finding must include:
- Vulnerability name (OWASP category)
- Severity: Critical / High / Medium / Low
- Affected line(s)
- Recommended fix (code snippet where possible)
```

**Key takeaway:** Same intent — completely different output quality. The meta-generated prompt will catch all 5 bugs planted in the file. The raw prompt will miss half of them.

------

## ▶ Step 4 — Save as a `.prompt.md` File (2 min)

**What to do:**

1. Create the file `.github/prompts/secure-review.prompt.md`
2. Paste the following:

```
---
agent: 'ask'
description: Review a Python file for OWASP Top 10 vulnerabilities
---

# Secure Code Review

**Goal:** Review the attached file for OWASP Top 10 vulnerabilities only.
Ignore style, performance, and non-security issues.

**Context:** Python 3.12, FastAPI, SQLAlchemy 2.0.
Errors must use typed classes from `errors.py`.
No raw SQL string formatting is permitted per `#file:.github/copilot-instructions.md`.

**Constraints:**
- Do not suggest architectural changes
- Focus only on exploitable security vulnerabilities
- Do not flag issues already handled by the framework

**Output:** Numbered list of findings. Each finding must include:
- Vulnerability name and OWASP Top 10 category
- Severity: Critical / High / Medium / Low
- Affected line(s)
- Recommended fix with a code snippet
```

3. Save the file

**Key takeaway:** This is now a team asset. Anyone on the team types `/secure-review` in Copilot Chat and instantly gets a senior security engineer's review workflow — no copy-pasting, no re-explaining.

------

## ▶ Step 5 — Invoke the Prompt File Live (3 min)

**What to do:**

1. In Copilot Chat, type:

   ```
   /secure-review #file:payments_controller.py
   ```
   
2. Copilot should identify all 5 planted issues:

   - SQL injection in `get_payment` and `refund_payment`
   - Sensitive card data in logs
   - Hardcoded secret key
   - Bare `except` swallowing errors
   - Missing input validation on `amount`

**Key takeaway:** One command. A scoped, structured, severity-ranked security review — using the prompt you engineered. This is what scales senior knowledge to the whole team.

------

## ✅ What you just covered

| Technique                                     | Demonstrated |
| :-------------------------------------------- | :----------- |
| `copilot-instructions.md` always-on context   | ✅ Step 1     |
| Meta-prompting with clarifying questions      | ✅ Step 2     |
| Poor prompt vs. structured prompt             | ✅ Step 3     |
| Saving a `.prompt.md` reusable file           | ✅ Step 4     |
| Invoking the prompt file with `#file` context | ✅ Step 5     |
