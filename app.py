import streamlit as st
import pandas as pd
import json
import os
from utils.data_handler import load_users, save_user, show_growth

# Page config
st.set_page_config(
    page_title="Koboc App",
    page_icon="📈",
    layout="wide"
)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = None

# Sidebar
with st.sidebar:
    st.title("📊 Koboc App")
    
    if not st.session_state.logged_in:
        menu = ["Login", "Sign Up"]
        choice = st.selectbox("Menu", menu)
    else:
        st.success(f"Welcome {st.session_state.username}!")
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.rerun()

# Main content
if not st.session_state.logged_in:
    if choice == "Sign Up":
        st.header("📝 Create New Account")
        with st.form("signup_form"):
            new_username = st.text_input("Username")
            new_password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Sign Up")
            
            if submit:
                users = load_users()
                if new_username in users:
                    st.error("Username already exists!")
                elif new_username and new_password:
                    users[new_username] = {
                        "password": new_password,
                        "history": []
                    }
                    save_user(users)
                    st.success("Account created! Please login.")
                else:
                    st.error("Please fill all fields")
    
    else:  # Login
        st.header("🔐 Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")
            
            if submit:
                users = load_users()
                if username in users and users[username]["password"] == password:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.rerun()
                else:
                    st.error("Invalid username or password")

else:  # Logged in area
    st.header(f"👋 Welcome, {st.session_state.username}!")
    
    # Load user data
    users = load_users()
    user_data = users[st.session_state.username]
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "📝 Add Entry", "📈 Growth"])
    
    with tab1:
        st.subheader("Your History")
        if user_data["history"]:
            df = pd.DataFrame(user_data["history"])
            df = df.groupby("date").sum().reset_index()
            
            # Display metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                total = df["net_profit"].sum()
                st.metric("Total Net Profit", f"${total:,.2f}")
            with col2:
                if len(df) > 1:
                    last = df["net_profit"].iloc[-1]
                    prev = df["net_profit"].iloc[-2]
                    change = ((last - prev) / prev * 100) if prev != 0 else 0
                    st.metric("Latest Change", f"{change:.1f}%")
            with col3:
                avg = df["net_profit"].mean()
                st.metric("Average", f"${avg:,.2f}")
            
            # Display chart
            st.line_chart(df.set_index("date")["net_profit"])
            
            # Show data table
            st.dataframe(df)
        else:
            st.info("No history yet. Add your first entry!")
    
    with tab2:
        st.subheader("Add New Entry")
        with st.form("add_entry_form"):
            date = st.date_input("Date")
            net_profit = st.number_input("Net Profit", min_value=0.0, step=100.0)
            submit = st.form_submit_button("Add Entry")
            
            if submit:
                # Add to history
                user_data["history"].append({
                    "date": str(date),
                    "net_profit": net_profit
                })
                users[st.session_state.username] = user_data
                save_user(users)
                st.success("Entry added successfully!")
                st.rerun()
    
    with tab3:
        st.subheader("Growth Analysis")
        result = show_growth(st.session_state.username)
        
        if "Koboc" in result:
            st.success(f"## {result}")
            
            # Show growth chart
            if user_data["history"]:
                df = pd.DataFrame(user_data["history"])
                df = df.groupby("date").sum().reset_index()
                df["growth"] = df["net_profit"].pct_change() * 100
                st.bar_chart(df.set_index("date")["growth"])
        else:
            st.warning(result)