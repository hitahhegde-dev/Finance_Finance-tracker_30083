import streamlit as st
import pandas as pd
from backend_fin import get_db_connection, create_table, add_transaction, get_transactions, get_aggregates
from datetime import date
import uuid

# --- PAGE SETUP ---
st.set_page_config(page_title="Finance Tracker", layout="wide")

# --- INITIALIZATION ---
create_table()

# --- APP LAYOUT ---
st.title("💸 Revenue and Expense Tracker")

# Main columns for layout
col1, col2 = st.columns([1, 2])

with col1:
    st.header("➕ Add a New Transaction")
    
    # Input form for adding a transaction
    with st.form("transaction_form", clear_on_submit=True):
        transaction_id = str(uuid.uuid4())
        transaction_date = st.date_input("Date", value=date.today())
        description = st.text_area("Description")
        amount = st.number_input("Amount", min_value=0.01, format="%.2f")
        transaction_type = st.selectbox("Type", ["Revenue", "Expense"])
        
        submit_button = st.form_submit_button("Add Transaction")
        
        if submit_button:
            if add_transaction(transaction_id, transaction_date, description, amount, transaction_type):
                st.success("Transaction added successfully!")
            st.rerun()

with col2:
    st.header("📊 Business Insights")
    
    # Fetch aggregated data
    total_count, total_revenue, total_expenses = get_aggregates()
    
    # Calculate Net Income
    net_income = total_revenue - total_expenses
    
    # Display metrics
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    
    with metric_col1:
        st.metric("Total Transactions", total_count)
    with metric_col2:
        st.metric("Total Revenue", f"₹{total_revenue:,.2f}")
    with metric_col3:
        st.metric("Total Expenses", f"₹{total_expenses:,.2f}")
    with metric_col4:
        st.metric("Net Income", f"₹{net_income:,.2f}")
    
    # --- DISPLAY & FILTERING ---
    st.header("📄 All Transactions")
    
    # Filtering and sorting options
    filter_type = st.selectbox("Filter by Type", ["All", "Revenue", "Expense"])
    sort_by = st.selectbox("Sort by", ["transaction_date", "amount"])
    sort_order = st.selectbox("Order", ["Descending", "Ascending"])

    # Map Streamlit options to database query parameters
    db_filter_type = filter_type if filter_type != "All" else None
    db_sort_order = "DESC" if sort_order == "Descending" else "ASC"
    
    # Fetch transactions based on user selection
    transactions_data = get_transactions(
        filter_type=db_filter_type, 
        sort_by=sort_by, 
        sort_order=db_sort_order
    )

    # Display transactions in a dataframe
    if transactions_data:
        df = pd.DataFrame(transactions_data, columns=['transaction_id', 'transaction_date', 'description', 'amount', 'type'])
        st.dataframe(df.set_index('transaction_id'))
    else:
        st.info("No transactions found.")