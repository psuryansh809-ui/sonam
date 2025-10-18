# sonam_death_clock.py
import streamlit as st
import datetime
import time
import json
import os

st.set_page_config(page_title="💖 Sonam Death Clock", page_icon="🕰️", layout="centered")

USERS_FILE = "users.json"

# ------------------- Utility functions -------------------
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def register_user(username, password):
    users = load_users()
    if username in users:
        return False, "Username already exists!"
    users[username] = {"password": password, "dob": None, "lifespan": None}
    save_users(users)
    return True, "Registration successful!"

def authenticate(username, password):
    users = load_users()
    if username in users and users[username]["password"] == password:
        return True
    return False

# ------------------- UI Pages -------------------
def show_login():
    st.markdown("<h2 style='text-align:center;color:#FF66CC;'>💖 Sonam Death Clock Login 💖</h2>", unsafe_allow_html=True)
    username = st.text_input("👤 Username")
    password = st.text_input("🔑 Password", type="password")

    if st.button("Login"):
        if authenticate(username, password):
            st.session_state["logged_in"] = True
            st.session_state["username"] = username
            st.success("Login successful!")
            st.experimental_rerun()
        else:
            st.error("Invalid username or password!")

    st.markdown("Don't have an account?")
    if st.button("Register Now"):
        st.session_state["register"] = True
        st.experimental_rerun()

def show_register():
    st.markdown("<h2 style='text-align:center;color:#FF66CC;'>📝 Register for Sonam Death Clock</h2>", unsafe_allow_html=True)
    username = st.text_input("👤 Choose a Username")
    password = st.text_input("🔑 Choose a Password", type="password")
    confirm = st.text_input("🔁 Confirm Password", type="password")

    if st.button("Register"):
        if password != confirm:
            st.error("Passwords do not match!")
        elif len(password) < 3:
            st.error("Password too short!")
        else:
            ok, msg = register_user(username, password)
            if ok:
                st.success(msg)
                time.sleep(1)
                st.session_state["register"] = False
                st.experimental_rerun()
            else:
                st.error(msg)

    if st.button("⬅️ Back to Login"):
        st.session_state["register"] = False
        st.experimental_rerun()

def show_dashboard(username):
    st.markdown(f"<h2 style='text-align:center;color:#FF66CC;'>💖 Welcome, {username}! 💖</h2>", unsafe_allow_html=True)
    users = load_users()
    user = users.get(username, {})

    dob_default = datetime.date(2000, 1, 1)
    if user.get("dob"):
        try:
            dob_default = datetime.date.fromisoformat(user["dob"])
        except Exception:
            dob_default = dob_default

    dob = st.date_input("📅 Enter your Date of Birth", dob_default)
    lifespan = st.number_input("⌛ Expected Lifespan (years)", 
                               min_value=1, max_value=150, 
                               value=int(user["lifespan"]) if user.get("lifespan") else 80)

    if st.button("💾 Save My Data"):
        user["dob"] = str(dob)
        user["lifespan"] = lifespan
        users[username] = user
        save_users(users)
        st.success("✅ Data saved!")

    if st.button("💫 Start Countdown"):
        death_year = dob.year + int(lifespan)
        death_date = datetime.date(death_year, dob.month, dob.day)
        fractional = lifespan - int(lifespan)
        if fractional:
            death_date += datetime.timedelta(days=int(round(fractional * 365.2425)))

        st.success(f"🗓️ Predicted Date of Death: **{death_date}**")

        placeholder = st.empty()
        bar = st.progress(0)

        while True:
            now = datetime.datetime.now()
            death_dt = datetime.datetime.combine(death_date, datetime.time(0, 0))
            remaining = death_dt - now

            if remaining.total_seconds() <= 0:
                placeholder.markdown("<h3 style='color:red;text-align:center;'>☠️ Time’s Up!</h3>", unsafe_allow_html=True)
                break

            days = remaining.days
            hours, rem = divmod(remaining.seconds, 3600)
            mins, secs = divmod(rem, 60)

            age = (datetime.date.today() - dob).days / 365.25
            progress = min(age / lifespan, 1.0)
            bar.progress(progress)

            placeholder.markdown(
                f"<h4 style='text-align:center;color:#00FFCC;'>⏰ {days}d {hours}h {mins}m {secs}s remaining</h4>",
                unsafe_allow_html=True,
            )

            time.sleep(1)

    if st.button("🚪 Logout"):
        st.session_state["logged_in"] = False
        st.session_state["username"] = None
        st.experimental_rerun()

# ------------------- Main Logic -------------------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "register" not in st.session_state:
    st.session_state["register"] = False

if st.session_state["register"]:
    show_register()
elif not st.session_state["logged_in"]:
    show_login()
else:
    show_dashboard(st.session_state["username"])
