import json
import os
import pandas as pd

DATA_FILE = "data/users.json"

def load_users():
    """Load users from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_user(users):
    """Save users to JSON file"""
    os.makedirs("data", exist_ok=True)
    with open(DATA_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def show_growth(username):
    """Calculate growth for a user"""
    users = load_users()

    if username not in users:
        return "User not found"

    if "history" not in users[username] or len(users[username]["history"]) < 2:
        return "Taariikh ku filan ma jirto."

    df = pd.DataFrame(users[username]["history"])
    df = df.groupby("date", as_index=False)["net_profit"].sum()
    df = df.sort_values("date")

    if len(df) < 2:
        return "Taariikh ku filan ma jirto."

    last = df["net_profit"].iloc[-1]
    prev = df["net_profit"].iloc[-2]

    growth = ((last - prev) / prev * 100) if prev != 0 else 0
    return f"Koboc bishii ugu dambeysay: {growth:.1f}%"