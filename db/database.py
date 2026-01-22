"""
SQLite database connection and operations
"""

import sqlite3
import os
from typing import Optional, Dict, List, Tuple
from datetime import datetime
from .models import CUSTOMERS_TABLE, BOOKINGS_TABLE
from app.config import DB_PATH


def get_db_connection():
    """Create and return database connection"""
    # Ensure db directory exists
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn


def init_database():
    """Initialize database tables"""
    conn = get_db_connection()
    try:
        conn.execute(CUSTOMERS_TABLE)
        conn.execute(BOOKINGS_TABLE)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def get_or_create_customer(name: str, email: str, phone: str) -> int:
    """
    Get existing customer or create new one
    Returns customer_id
    """
    conn = get_db_connection()
    try:
        # Check if customer exists
        cursor = conn.execute(
            "SELECT customer_id FROM customers WHERE email = ?",
            (email,)
        )
        row = cursor.fetchone()
        
        if row:
            customer_id = row[0]
            # Update phone if changed
            conn.execute(
                "UPDATE customers SET phone = ?, name = ? WHERE customer_id = ?",
                (phone, name, customer_id)
            )
        else:
            # Create new customer
            cursor = conn.execute(
                "INSERT INTO customers (name, email, phone) VALUES (?, ?, ?)",
                (name, email, phone)
            )
            customer_id = cursor.lastrowid
        
        conn.commit()
        return customer_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def save_booking(customer_id: int, booking_type: str, date: str, time: str, status: str = "confirmed") -> int:
    """
    Save booking to database
    Returns booking_id
    """
    conn = get_db_connection()
    try:
        cursor = conn.execute(
            """INSERT INTO bookings (customer_id, booking_type, date, time, status)
               VALUES (?, ?, ?, ?, ?)""",
            (customer_id, booking_type, date, time, status)
        )
        booking_id = cursor.lastrowid
        conn.commit()
        return booking_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def get_all_bookings() -> List[Dict]:
    """Get all bookings with customer details"""
    conn = get_db_connection()
    try:
        cursor = conn.execute("""
            SELECT 
                b.id as booking_id,
                c.name,
                c.email,
                c.phone,
                b.booking_type,
                b.date,
                b.time,
                b.status,
                b.created_at
            FROM bookings b
            JOIN customers c ON b.customer_id = c.customer_id
            ORDER BY b.created_at DESC
        """)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except Exception as e:
        raise e
    finally:
        conn.close()


def filter_bookings(name: Optional[str] = None, email: Optional[str] = None, date: Optional[str] = None) -> List[Dict]:
    """Filter bookings by name, email, or date"""
    conn = get_db_connection()
    try:
        query = """
            SELECT 
                b.id as booking_id,
                c.name,
                c.email,
                c.phone,
                b.booking_type,
                b.date,
                b.time,
                b.status,
                b.created_at
            FROM bookings b
            JOIN customers c ON b.customer_id = c.customer_id
            WHERE 1=1
        """
        params = []
        
        if name:
            query += " AND c.name LIKE ?"
            params.append(f"%{name}%")
        
        if email:
            query += " AND c.email LIKE ?"
            params.append(f"%{email}%")
        
        if date:
            query += " AND b.date = ?"
            params.append(date)
        
        query += " ORDER BY b.created_at DESC"
        
        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except Exception as e:
        raise e
    finally:
        conn.close()
