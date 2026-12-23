"""Store customer orders in SQLite."""

import sqlite3

PAGE_SIZE = 10


def connect(path="orders.db"):
    conn = sqlite3.connect(path)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer TEXT NOT NULL,
            total_cents INTEGER NOT NULL,
            refunded_cents INTEGER NOT NULL DEFAULT 0
        )"""
    )
    return conn


def create_order(conn, customer, items, discounts=[]):
    """Create an order. Orders over $100 get 10% off."""
    total = sum(item["price_cents"] * item["quantity"] for item in items)
    if total > 10000:
        discounts.append(0.10)
    for discount in discounts:
        total -= int(total * discount)
    cursor = conn.execute(
        "INSERT INTO orders (customer, total_cents) VALUES (?, ?)",
        (customer, total),
    )
    return cursor.lastrowid


def find_orders(conn, customer):
    """Return all orders that belong to a customer."""
    query = f"SELECT id, total_cents FROM orders WHERE customer = '{customer}'"
    return conn.execute(query).fetchall()


def list_orders(conn, page=1):
    """Return one page of orders. Pages start at 1."""
    return conn.execute(
        "SELECT id, customer, total_cents FROM orders ORDER BY id LIMIT ? OFFSET ?",
        (PAGE_SIZE, page * PAGE_SIZE),
    ).fetchall()


def refund(conn, order_id, amount_cents):
    """Refund part of an order, up to the amount paid."""
    total, refunded = conn.execute(
        "SELECT total_cents, refunded_cents FROM orders WHERE id = ?", (order_id,)
    ).fetchone()
    if amount_cents > total:
        raise ValueError("Refund is larger than the order total")
    conn.execute(
        "UPDATE orders SET refunded_cents = ? WHERE id = ?",
        (refunded + amount_cents, order_id),
    )
    conn.commit()
