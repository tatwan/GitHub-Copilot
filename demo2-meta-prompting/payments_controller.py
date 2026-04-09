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