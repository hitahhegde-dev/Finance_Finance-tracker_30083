import psycopg2
import streamlit as st
from datetime import date
from decimal import Decimal

# --- DATABASE CONNECTION ---
@st.cache_resource
def get_db_connection():
    """Establishes and caches a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host="localhost",
        database="fin_tracker",
        user="postgres",
        password="5432"
    )

# --- DATABASE SETUP ---
def create_table():
    """Creates the transactions table if it doesn't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id VARCHAR(255) PRIMARY KEY,
            transaction_date DATE NOT NULL,
            description TEXT,
            amount DECIMAL(10, 2) NOT NULL,
            type VARCHAR(20) -- 'Revenue' or 'Expense'
        );
    """)
    conn.commit()
    cursor.close()
    conn.close()

# --- CRUD OPERATIONS ---

# C - CREATE
def add_transaction(transaction_id, transaction_date, description, amount, transaction_type):
    """Inserts a new transaction into the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO transactions (transaction_id, transaction_date, description, amount, type) VALUES (%s, %s, %s, %s, %s)",
            (transaction_id, transaction_date, description, amount, transaction_type)
        )
        conn.commit()
        return True
    except psycopg2.Error as e:
        st.error(f"Error adding transaction: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

# R - READ
def get_transactions(filter_type=None, sort_by='transaction_date', sort_order='DESC'):
    """
    Fetches transactions from the database with optional filtering and sorting.
    
    Args:
        filter_type (str, optional): 'Revenue', 'Expense', or None for all.
        sort_by (str, optional): Column to sort by. 'transaction_date' or 'amount'.
        sort_order (str, optional): 'ASC' or 'DESC'.
        
    Returns:
        list: A list of tuples containing transaction data.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM transactions"
    params = []
    
    if filter_type:
        query += " WHERE type = %s"
        params.append(filter_type)
        
    if sort_by in ['transaction_date', 'amount']:
        order = 'ASC' if sort_order == 'ASC' else 'DESC'
        query += f" ORDER BY {sort_by} {order}"
        
    cursor.execute(query, tuple(params))
    transactions = cursor.fetchall()
    cursor.close()
    conn.close()
    return transactions

# --- AGGREGATIONS & INSIGHTS ---

def get_aggregates():
    """Calculates total count, sum of revenue, and sum of expenses."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total count of all transactions
    cursor.execute("SELECT COUNT(*) FROM transactions")
    total_count = cursor.fetchone()[0]
    
    # Total revenue
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'Revenue'")
    total_revenue = cursor.fetchone()[0] or Decimal('0.00')
    
    # Total expenses
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'Expense'")
    total_expenses = cursor.fetchone()[0] or Decimal('0.00')
    
    cursor.close()
    conn.close()
    return total_count, total_revenue, total_expenses