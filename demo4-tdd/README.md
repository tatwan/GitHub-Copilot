# Demo 4 — TDD with Agent Mode: Red → Green → Refactor

**Duration:** ~13 minutes
**Section:** Agent Mode for Complex Tasks
**Goal:** Use Plan Mode to design a `calculate_discount` function with 4 discount types. The agent writes the interface, then failing tests (Red), then the implementation (Green), then a cleanup refactor pass — all verified by running tests at each phase.

---

## 🎯 What This Demo Is About

Demo 3 showed Agent Mode *refactoring* existing code. This demo shows Agent Mode *building something new from scratch* — and doing it the right way: **Test-Driven Development**.

### What Is TDD and Why Does It Matter?

**Test-Driven Development (TDD)** inverts the normal development flow:

| Normal Flow | TDD Flow |
|---|---|
| 1. Write the code | 1. Write the tests (they fail — Red) |
| 2. Write tests to cover it | 2. Write code to pass the tests (Green) |
| 3. Refactor if there's time | 3. Refactor with confidence (tests are your safety net) |

The traditional problem with TDD: writing failing tests first is tedious and requires discipline. Most developers skip it. Most teams talk about it but don't do it.

**Agent Mode changes this equation entirely.** The agent doesn't get tired, doesn't skip steps, and can run the tests repeatedly to verify its own output. TDD becomes the *natural* way to work with an agent — because the tests are exactly the contract the agent needs to succeed without hallucinating behavior.

### The Key Insight: Tests as an Executable Contract

When you write tests first, you're defining **what the code must do** before anyone tries to implement it. The agent can't invent edge cases or add undocumented behavior — it has to satisfy the tests, nothing more and nothing less.

This is why agent-driven TDD is actually *safer* than having a human implement code without tests: the agent's output is continuously verified by an executable specification.

### The Three Phases You'll See Live

```
🔴 RED    — Tests exist, implementation does not. pytest fails.
             This confirms the spec is written before any code.

🟢 GREEN  — Agent writes the implementation. pytest passes.
             The agent was guided entirely by the test contract.

🔵 REFACTOR — Agent improves the internal structure.
               Tests still pass — no behavior changed.
```

### What You're Building

A `DiscountService` that handles four discount types — the kind of feature that exists in virtually every e-commerce or financial platform:

- **PERCENTAGE** — a flat % off (e.g., 10% off)
- **FIXED** — a dollar amount off (e.g., $20 off)
- **BUY_X_GET_Y** — buy X items, get Y free (e.g., buy 2, get 1)
- **TIERED** — escalating discounts based on quantity thresholds (e.g., 5% for 5–9 units, 10% for 10+)

The business rules are non-trivial — especially `BUY_X_GET_Y` with multiple cycles and `TIERED` with threshold lookup logic.

---

## ⚠️ VSCode Workspace Setup

**Open `demo4-tdd/` as its own VSCode workspace** — not the parent `demo/` folder.

```bash
code "/path/to/demo/demo4-tdd"
```

> **Why this matters:** Two things depend on the workspace root: (1) `.github/copilot-instructions.md` must be at root for Copilot to read it automatically — the TDD instruction (`Tests must be written BEFORE implementation`) shapes the agent's behavior in Step 2. (2) `from errors import ...` in the agent-generated code resolves from the workspace root. A parent folder breaks both.

---

## Starting File Structure

```
demo4-tdd/
├── .github/
│   └── copilot-instructions.md    ← reuse from Demo 2
├── requirements.txt
└── tests/                         ← empty to start
```

## Target Structure After Demo (Agent builds this)

```
demo4-tdd/
├── discounts/
│   ├── __init__.py
│   ├── interfaces.py              ← IDiscountService interface
│   └── discount_service.py       ← implementation
├── errors.py
├── requirements.txt
└── tests/
    └── test_discount_service.py   ← tests Agent writes
```

------

## `requirements.txt`

```
pytest
pytest-cov
pydantic
```

## `errors.py`

```python
class AppError(Exception):
    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code
        super().__init__(self.message)

class ValidationError(AppError):
    def __init__(self, message: str):
        super().__init__(message, code=422)

class DiscountError(AppError):
    def __init__(self, message: str):
        super().__init__(message, code=400)
```

## `.github/copilot-instructions.md`

```
# Copilot Instructions

## Stack
- Python 3.12
- pytest for testing, pytest-cov for coverage
- Pydantic v2 for data validation

## Code Style
- All functions must have type hints and docstrings
- Raise typed errors from `errors.py` — never raise plain `Exception`
- Prefer functional patterns

## Testing
- Minimum 80% coverage
- Every new function needs a unit test
- Tests must be written BEFORE implementation in TDD workflow
```

## Step-by-Step Guide

------

## ▶ Step 1 — Understand the TDD Philosophy (1 min)

Open an empty editor. Don't type anything yet.

**Key concept:** Traditional flow: write code, then tests. TDD flips this — tests first, implementation second. The tests become an *executable contract*. Agent Mode cannot hallucinate code that violates them because it runs the tests to verify its own output. You're about to do a full Red → Green → Refactor cycle, machine speed.

------

## ▶ Step 2 — Plan Mode: Design the Interface (3 min)

**What to do:**

1. Open Copilot Chat, switch to **Plan** mode
2. Enter this prompt:

```
Design and implement a calculate_discount system using TDD.

The system must support 4 discount types:
1. PERCENTAGE  — e.g. 10% off the original price
2. FIXED       — e.g. $20 off the original price
3. BUY_X_GET_Y — buy X items, get Y items free (same unit price)
4. TIERED      — different % discount based on quantity thresholds
                 e.g. 5% for 5–9 units, 10% for 10–19, 15% for 20+

Follow this strict TDD order:
Step 1 — Create the interface file discounts/interfaces.py
Step 2 — Write FAILING tests in tests/test_discount_service.py
         (no implementation yet — tests must fail at this point)
Step 3 — Implement discounts/discount_service.py to make all tests pass
Step 4 — Refactor to eliminate duplication, all tests must still pass

Use typed errors from errors.py.
Follow .github/copilot-instructions.md conventions.
```

3. Let Copilot ask clarifying questions — answer them:
   - *Should discounts stack or be mutually exclusive?* → Mutually exclusive, one type per call
   - *What should happen if price or quantity is zero or negative?* → Raise `ValidationError`
   - *For TIERED, what if quantity is below the lowest threshold?* → Apply 0% (no discount)

**Key takeaway:** These are exactly the questions a senior engineer would ask in a design review. Plan Mode surfaces them before a single line of code is written.

------

## ▶ Step 3 — Review the Plan & Approve (1 min)

**What to do:**

1. Review the generated 4-step plan
2. Note that **Step 2 explicitly says tests must fail** — this is the Red gate
3. Click **Start Implementation**

------

## ▶ Step 4 — Agent Writes the Interface (1 min)

Watch Agent create `discounts/interfaces.py`. It will produce something like this:

```python
from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional
from pydantic import BaseModel


class DiscountType(str, Enum):
    PERCENTAGE = "PERCENTAGE"
    FIXED = "FIXED"
    BUY_X_GET_Y = "BUY_X_GET_Y"
    TIERED = "TIERED"


class TieredTier(BaseModel):
    min_quantity: int
    discount_percent: float


class DiscountRequest(BaseModel):
    discount_type: DiscountType
    original_price: float
    quantity: int = 1
    # PERCENTAGE
    percent: Optional[float] = None
    # FIXED
    fixed_amount: Optional[float] = None
    # BUY_X_GET_Y
    buy_x: Optional[int] = None
    get_y: Optional[int] = None
    # TIERED
    tiers: Optional[list[TieredTier]] = None


class IDiscountService(ABC):

    @abstractmethod
    def calculate(self, request: DiscountRequest) -> float:
        """
        Calculate the final price after applying the discount.
        Returns the discounted total price (not the discount amount).
        Raises ValidationError for invalid inputs.
        Raises DiscountError for invalid discount configuration.
        """
        ...
```

**Key takeaway:** The interface is a contract. It defines *what* the service does — inputs, outputs, errors — with zero implementation. This is the spec that both the tests and the implementation will be written against.

------

## ▶ Step 5 — 🔴 Red Phase: Agent Writes Failing Tests (2 min)

**What to do:**

1. Watch Agent write `tests/test_discount_service.py`
2. Watch it run `pytest` — **tests fail** because there's no implementation yet
3. Check the terminal output — red failures

**Key takeaway:** Red phase confirmed. The tests exist, they define the expected behavior precisely, and they fail because nothing implements them yet. This is the goal — you have your contract.

The tests Agent writes will look like this:

```python
import pytest
from discounts.interfaces import DiscountRequest, DiscountType, TieredTier
from discounts.discount_service import DiscountService
from errors import ValidationError, DiscountError

service = DiscountService()


# ── PERCENTAGE ─────────────────────────────────────────────────────────────

def test_percentage_discount_basic():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=100.0,
        quantity=1,
        percent=10.0
    )
    assert service.calculate(req) == 90.0

def test_percentage_discount_multiple_quantity():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=50.0,
        quantity=3,
        percent=20.0
    )
    assert service.calculate(req) == 120.0  # (50 * 3) * 0.80

def test_percentage_over_100_raises_error():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=100.0,
        quantity=1,
        percent=110.0
    )
    with pytest.raises(DiscountError):
        service.calculate(req)


# ── FIXED ──────────────────────────────────────────────────────────────────

def test_fixed_discount_basic():
    req = DiscountRequest(
        discount_type=DiscountType.FIXED,
        original_price=100.0,
        quantity=2,
        fixed_amount=15.0
    )
    assert service.calculate(req) == 185.0  # (100 * 2) - 15

def test_fixed_discount_exceeds_price_raises_error():
    req = DiscountRequest(
        discount_type=DiscountType.FIXED,
        original_price=10.0,
        quantity=1,
        fixed_amount=50.0
    )
    with pytest.raises(DiscountError):
        service.calculate(req)


# ── BUY_X_GET_Y ────────────────────────────────────────────────────────────

def test_buy_x_get_y_basic():
    # Buy 2 get 1 free, quantity=3 → pay for 2
    req = DiscountRequest(
        discount_type=DiscountType.BUY_X_GET_Y,
        original_price=30.0,
        quantity=3,
        buy_x=2,
        get_y=1
    )
    assert service.calculate(req) == 60.0  # pay for 2 units

def test_buy_x_get_y_multiple_cycles():
    # Buy 2 get 1 free, quantity=6 → pay for 4
    req = DiscountRequest(
        discount_type=DiscountType.BUY_X_GET_Y,
        original_price=20.0,
        quantity=6,
        buy_x=2,
        get_y=1
    )
    assert service.calculate(req) == 80.0  # pay for 4 units


# ── TIERED ─────────────────────────────────────────────────────────────────

def test_tiered_below_threshold_no_discount():
    req = DiscountRequest(
        discount_type=DiscountType.TIERED,
        original_price=10.0,
        quantity=3,
        tiers=[
            TieredTier(min_quantity=5, discount_percent=5.0),
            TieredTier(min_quantity=10, discount_percent=10.0),
        ]
    )
    assert service.calculate(req) == 30.0  # no discount

def test_tiered_mid_threshold():
    req = DiscountRequest(
        discount_type=DiscountType.TIERED,
        original_price=10.0,
        quantity=7,
        tiers=[
            TieredTier(min_quantity=5, discount_percent=5.0),
            TieredTier(min_quantity=10, discount_percent=10.0),
        ]
    )
    assert service.calculate(req) == 66.5  # 70 * 0.95

def test_tiered_highest_threshold():
    req = DiscountRequest(
        discount_type=DiscountType.TIERED,
        original_price=10.0,
        quantity=15,
        tiers=[
            TieredTier(min_quantity=5, discount_percent=5.0),
            TieredTier(min_quantity=10, discount_percent=10.0),
        ]
    )
    assert service.calculate(req) == 135.0  # 150 * 0.90


# ── VALIDATION ─────────────────────────────────────────────────────────────

def test_negative_price_raises_validation_error():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=-10.0,
        quantity=1,
        percent=10.0
    )
    with pytest.raises(ValidationError):
        service.calculate(req)

def test_zero_quantity_raises_validation_error():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=100.0,
        quantity=0,
        percent=10.0
    )
    with pytest.raises(ValidationError):
        service.calculate(req)
```

------

## ▶ Step 6 — 🟢 Green Phase: Agent Implements to Pass Tests (3 min)

**What to do:**

1. Watch Agent create `discounts/discount_service.py`
2. Watch it run `pytest` — **all tests pass** ✅
3. Check the terminal green output

**Key takeaway:** Green phase. The implementation was guided entirely by the tests — it couldn't invent behavior because the tests define every boundary. This is spec-driven development.

The implementation Agent writes will look like this:

```python
import math
from discounts.interfaces import IDiscountService, DiscountRequest, DiscountType
from errors import ValidationError, DiscountError


class DiscountService(IDiscountService):
    """Concrete implementation of IDiscountService."""

    def calculate(self, request: DiscountRequest) -> float:
        """Calculate the final price after applying the discount."""
        self._validate(request)

        if request.discount_type == DiscountType.PERCENTAGE:
            return self._apply_percentage(request)
        elif request.discount_type == DiscountType.FIXED:
            return self._apply_fixed(request)
        elif request.discount_type == DiscountType.BUY_X_GET_Y:
            return self._apply_buy_x_get_y(request)
        elif request.discount_type == DiscountType.TIERED:
            return self._apply_tiered(request)

    def _validate(self, request: DiscountRequest) -> None:
        if request.original_price <= 0:
            raise ValidationError("original_price must be greater than 0")
        if request.quantity <= 0:
            raise ValidationError("quantity must be greater than 0")

    def _apply_percentage(self, request: DiscountRequest) -> float:
        if request.percent is None or request.percent > 100:
            raise DiscountError("percent must be between 0 and 100")
        total = request.original_price * request.quantity
        return round(total * (1 - request.percent / 100), 2)

    def _apply_fixed(self, request: DiscountRequest) -> float:
        total = request.original_price * request.quantity
        if request.fixed_amount is None or request.fixed_amount > total:
            raise DiscountError("fixed_amount cannot exceed total price")
        return round(total - request.fixed_amount, 2)

    def _apply_buy_x_get_y(self, request: DiscountRequest) -> float:
        cycle = request.buy_x + request.get_y
        full_cycles = math.floor(request.quantity / cycle)
        remainder = request.quantity % cycle
        paid_units = (full_cycles * request.buy_x) + min(remainder, request.buy_x)
        return round(paid_units * request.original_price, 2)

    def _apply_tiered(self, request: DiscountRequest) -> float:
        total = request.original_price * request.quantity
        if not request.tiers:
            return round(total, 2)
        sorted_tiers = sorted(request.tiers, key=lambda t: t.min_quantity, reverse=True)
        for tier in sorted_tiers:
            if request.quantity >= tier.min_quantity:
                return round(total * (1 - tier.discount_percent / 100), 2)
        return round(total, 2)
```

------

## ▶ Step 7 — 🔵 Refactor Phase (2 min)

**What to do:**
In Copilot Chat (Agent mode), type:

```text
Refactor DiscountService to eliminate any duplication between
_apply_percentage and _apply_tiered — both compute a percentage
reduction on a total. Extract a shared helper method.
All tests must still pass. Do not change public signatures.
```

Watch Agent extract a `_apply_percent_reduction(total, percent)` helper, update both methods to use it, and re-run tests — still green ✅

**Key takeaway:** Refactor phase. The internal design improved without changing any behavior. The tests are the safety net — if anything broke, you'd know immediately. This is the full TDD cycle: Red → Green → Refactor, machine verified.

**Optional discovery prompt:**

```
Review this implementation. Are there any code smells, duplicated logic, violations of the Single Responsibility Principle, or anti-patterns? Do not write any code yet. Give me a numbered list of up to 3 specific refactoring opportunities.
```

------

## ✅ What you just covered

| TDD Phase  | Technique                              | Demonstrated |
| :--------- | :------------------------------------- | :----------- |
| Design     | Plan Mode interface-first              | ✅ Step 2–3   |
| 🔴 Red      | Agent writes failing tests             | ✅ Step 5     |
| 🟢 Green    | Agent implements to pass tests         | ✅ Step 6     |
| 🔵 Refactor | Agent cleans up, tests still green     | ✅ Step 7     |
| Throughout | Executable contract, self-verification | ✅ All steps  |
