# Demo 5 — Agent Mode + MCP: Cross-Tool Automation in One Prompt

**Duration:** ~10 minutes
**Section:** Agent Mode — MCP & Advanced Capabilities
**Goal:** Connect Agent Mode to GitHub via MCP to read a real issue, implement the described feature across files, run tests, and create a draft PR — all from a single prompt without leaving VSCode.

---

## 🎯 What This Demo Is About

Demos 3 and 4 showed Agent Mode working entirely within your local codebase. This demo shows what happens when you connect Agent Mode to **external tools** — specifically GitHub.

This is the ceiling of what GitHub Copilot Agent Mode can currently do: a single prompt that spans your entire engineering workflow from backlog to pull request.

### What Is MCP?

**MCP (Model Context Protocol)** is an open standard (released by Anthropic, adopted broadly including by GitHub) that allows AI agents to connect to external tools and services using a standardized protocol.

Think of MCP as the plugin system for AI agents. Without MCP, Copilot can only see and modify your local files. With MCP, Copilot gains new capabilities through "tools" — in this demo, GitHub tools that let it:

- Read issues from a repository
- Create pull requests
- Assign and link issues
- Add reviewers

MCP became generally available in November 2025 and is now production-ready. The GitHub MCP server is maintained by GitHub and uses OAuth for authentication — no hardcoded tokens.

### The Ticket-to-PR Workflow

In a typical engineering team, a feature request goes through this cycle:

```
Product writes a GitHub Issue
  ↓
Developer reads the issue
  ↓
Developer understands the codebase
  ↓
Developer implements the feature
  ↓
Developer writes tests
  ↓
Developer verifies tests pass
  ↓
Developer opens a PR linked to the issue
```

Every step in that chain involves context switching — Jira/GitHub in the browser, the editor, the terminal, back to the browser. Each switch has friction and introduces the possibility of missing something.

**In this demo, you replace that entire chain with one prompt.** Agent Mode reads the issue, understands the codebase, implements the feature, runs the tests, and creates the PR — without leaving VSCode.

### What This Demo Builds On

This demo uses the `DiscountService` codebase from Demo 4 as its starting point. The agent will extend it with a new `FLASH` discount type — a time-limited percentage discount that only applies within a valid datetime window.

This is a meaningful feature that touches multiple files (`interfaces.py`, `discount_service.py`, `test_discount_service.py`) and requires understanding the existing architecture — exactly the kind of task an agent with codebase context handles well.

### The Broader Point

The engineers who master this workflow don't just write code faster — they change *what kind of work they do*. You stop being a code writer and start being an engineering orchestrator: you define the spec (the GitHub issue), you verify the output (the PR), and the agent handles the implementation in between.

---

## Prerequisites & Setup (Do This Before Starting)

## ⚠️ VSCode Workspace Setup

**Open `demo5-mcp/` — or your cloned GitHub repo — as its own VSCode workspace.** This is the strongest workspace constraint of all 5 demos.

```bash
# Clone your GitHub repo (not the local demo folder directly)
git clone https://github.com/YOUR_USERNAME/demo5-mcp
code demo5-mcp
```

> **Why this matters:** This demo has three workspace-root dependencies that all break if you open a parent folder:
> 1. `.github/copilot-instructions.md` — must be at root for Copilot to read it
> 2. `.vscode/mcp.json` — VSCode loads MCP server config only from the workspace root's `.vscode/` folder
> 3. The GitHub remote origin — MCP's OAuth flow and issue/PR tools are scoped to the repo that the workspace root is associated with
>
> Additionally, this demo should be run from your **cloned GitHub repo**, not from the local copy in the `demo/` folder — because the MCP tools need a real GitHub remote to read issues and create PRs.

---

## 1. Install the GitHub MCP Server in VSCode

Add this to your `.vscode/mcp.json` in the project folder:

```json
{
  "servers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/",
      "gallery": true
    }
  }
}
```

> When VSCode prompts you to authenticate, sign in with your GitHub account. This uses OAuth — no hardcoded tokens needed.

## 2. Create a Real GitHub Repository

1. Create a repo called `demo5-mcp` on GitHub
2. Push the starter files below to it
3. Create **two GitHub Issues** in the repo (instructions below)
4. Clone the repo locally and open it in VSCode

------

## Starter File Structure

```
demo5-mcp/
├── .github/
│   ├── copilot-instructions.md
│   └── prompts/
│       └── secure-review.prompt.md   ← reuse from Demo 2
├── .vscode/
│   └── mcp.json                      ← MCP config above
├── discounts/
│   ├── __init__.py
│   ├── interfaces.py                 ← reuse from Demo 4
│   └── discount_service.py          ← reuse from Demo 4
├── errors.py
├── requirements.txt
└── tests/
    └── test_discount_service.py      ← reuse from Demo 4
```

> **You can reuse all files from Demo 4** — this demo builds directly on top of that codebase.

------

## GitHub Issues to Create Before Starting

## Issue #1 — Feature Request

**Title:** `Add FLASH discount type — time-limited percentage discount`

**Body:**

```
## Feature Request

We need a new discount type called FLASH that applies a percentage
discount only if the current time falls within a valid window.

### Requirements
- New discount type: `FLASH`
- Takes a `percent` (same as PERCENTAGE type)
- Takes `valid_from` and `valid_until` as ISO datetime strings
- If current time is within the window → apply the percentage discount
- If current time is OUTSIDE the window → raise `DiscountError`
  with message: "Flash discount has expired" or "Flash discount not yet active"
- Must include unit tests for: active window, expired, not-yet-active,
  and missing window fields
- Follow all conventions in copilot-instructions.md

### Acceptance Criteria
- [ ] `DiscountType.FLASH` added to the enum
- [ ] `valid_from` and `valid_until` fields added to `DiscountRequest`
- [ ] Implementation passes all new and existing tests
- [ ] No changes to existing discount type behavior
```

------

## Issue #2 — Bug Report

**Title:** `BUY_X_GET_Y gives wrong result when quantity equals exactly buy_x`

**Body:**

```
## Bug Report

When quantity equals exactly `buy_x` (no free items should apply),
the calculation is correct — but the test coverage doesn't include
this edge case, leaving the boundary unverified.

### Steps to Reproduce
quantity=2, buy_x=2, get_y=1, price=30.0
Expected: 60.0 (pay for all 2, no free items triggered)
Current behavior: untested boundary

### Acceptance Criteria
- [ ] Add a regression test for quantity == buy_x (no free items)
- [ ] Add a regression test for quantity == buy_x + get_y (exactly one cycle)
- [ ] All tests pass
```

------

## Step-by-Step Guide

------

## ▶ Step 1 — Review the MCP Setup (1 min)

**What to do:**

1. Open `.vscode/mcp.json` — read through it
2. Open the Copilot Chat panel — look for the MCP tools indicator (plug icon or "Connected tools")

**Key takeaway:** This one JSON file connects Copilot Agent Mode to GitHub. No hardcoded tokens — it uses OAuth, the same secure standard enterprise SSO uses. MCP became GA in November 2025, which means this is production-ready, not a prototype.

------

## ▶ Step 2 — Single Prompt: Read Issue → Implement → Test → PR (5 min)

**What to do:**

1. Switch Copilot Chat to **Agent** mode
2. Enter this single prompt:

```
Use the GitHub MCP tool to read issue #1 in this repository.

Then:
1. Implement the feature exactly as described in the issue
2. Follow all conventions in .github/copilot-instructions.md
3. Run the full test suite — all existing and new tests must pass
4. Create a draft Pull Request with:
   - Title: "feat: Add FLASH discount type"
   - Body summarizing what was implemented
   - Link to issue #1
   - Assign it to <YOURNAME>
```

> 🔁 Replace `<YOURNAME>` with your actual GitHub username.

3. Watch each step as Agent executes:
   - MCP reads Issue #1 from GitHub
   - Agent analyzes the existing codebase structure
   - Adds `FLASH` to the `DiscountType` enum in `interfaces.py`
   - Adds `valid_from` / `valid_until` fields to `DiscountRequest`
   - Implements `_apply_flash()` in `discount_service.py`
   - Writes 4 new tests in `test_discount_service.py`
   - Runs `pytest` — all tests green ✅
   - MCP creates the draft PR on GitHub and links to the issue

**Key takeaway:** One prompt. Copilot read a GitHub issue, understood the codebase, implemented the feature, verified it with tests, and opened a PR — all without switching to a browser, copying text, or writing a single line of code manually.

------

## ▶ Step 3 — Review the PR on GitHub (1 min)

**What to do:**

1. Open GitHub in the browser
2. Navigate to the repo's Pull Requests tab — the draft PR is there ✅
3. Review the PR body — it references Issue #1 and summarizes the implementation

**Key takeaway:** The entire engineering workflow — from ticket to PR — in one prompt. This is what Agent Mode + MCP means for productivity at scale.

------

## ▶ Step 4 — Bug Fix Issue (Bonus if Time Allows, 2 min)

**What to do:**
In Copilot Chat (Agent mode), type:

```
Use the GitHub MCP tool to read issue #2 in this repository.
Add the missing regression tests exactly as described.
Run the full test suite — all tests must pass.
Create a draft PR titled "test: Add BUY_X_GET_Y boundary regression tests"
linked to issue #2.
```

Watch Agent add the two boundary tests, confirm green, and open a second PR.

**Key takeaway:** Bug fix, regression test, PR — same single-prompt pattern. Once you learn it, every issue in your backlog becomes a one-liner.

------

## 📄 What the FLASH Implementation Looks Like

Here's what the agent produces — review it after it runs:

**Addition to `discounts/interfaces.py`:**

```python
from datetime import datetime

class DiscountType(str, Enum):
    PERCENTAGE = "PERCENTAGE"
    FIXED = "FIXED"
    BUY_X_GET_Y = "BUY_X_GET_Y"
    TIERED = "TIERED"
    FLASH = "FLASH"            # ← new

class DiscountRequest(BaseModel):
    # ... existing fields ...
    valid_from: Optional[datetime] = None     # ← new
    valid_until: Optional[datetime] = None    # ← new
```

**Addition to `discounts/discount_service.py`:**

```python
from datetime import datetime, timezone

def _apply_flash(self, request: DiscountRequest) -> float:
    """Apply a time-limited percentage discount."""
    now = datetime.now(timezone.utc)

    if not request.valid_from or not request.valid_until:
        raise DiscountError("FLASH discount requires valid_from and valid_until")

    if now < request.valid_from:
        raise DiscountError("Flash discount not yet active")

    if now > request.valid_until:
        raise DiscountError("Flash discount has expired")

    if request.percent is None or request.percent > 100:
        raise DiscountError("percent must be between 0 and 100")

    total = request.original_price * request.quantity
    return round(total * (1 - request.percent / 100), 2)
```

------

## ✅ What you just covered

| Capability                                | Demonstrated |
| :---------------------------------------- | :----------- |
| MCP server connection to GitHub           | ✅ Step 1     |
| Agent reads a real GitHub issue           | ✅ Step 2     |
| Multi-file implementation from issue spec | ✅ Step 2     |
| Automated test run verification           | ✅ Step 2     |
| Draft PR creation linked to issue         | ✅ Step 3     |
| Full ticket-to-PR workflow in one prompt  | ✅ Step 2–3   |

------

## Closing Thought

> "You've now seen the full spectrum — from a single inline completion all the way to an autonomous agent reading your backlog, writing code, running tests, and opening PRs. The engineers who master this workflow don't just write code faster — they change *what kind of work they do*. You stop being a code writer and start being an engineering orchestrator."
