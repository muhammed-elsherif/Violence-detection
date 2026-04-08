import streamlit as st
import sqlite3
import requests
import importlib
import os

st.set_page_config(page_title="Dynamic Pages Demo")

# get query params
# page = query_params.get("pagename", ["main"])[0]
page = st.query_params.pagename

page_file = f"pages2/{page}.py"

if page != "main" and os.path.exists(page_file):
    spec = importlib.util.spec_from_file_location(page, page_file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
else:
    st.title("Main Page")
    st.write("Use ?page=page1 or ?page=page2 to load another page.")


# token = st.query_params["token"]
# user = st.query_params.user

# try:
#     resp = requests.get("http://localhost:8000/verify", headers={"Authorization": f"Bearer {token}"})
#     if resp.status_code != 200:
#         st.error("Unauthorized")
#         st.stop()
#     logged_user = resp.json()["user"]

#     if logged_user != user:
#         st.error("Access denied")
#         st.stop()
# except Exception:
#     st.error("Auth check failed")
#     st.stop()

# st.write(f"Welcome {logged_user}, this is your private page.")

# if not token:
#     st.error("Unauthorized access")
#     st.stop()

# conn = sqlite3.connect("users.db")
# cur = conn.cursor()
# cur.execute("SELECT username, page FROM users WHERE token=?", (token,))
# row = cur.fetchone()

# if not row:
#     st.error("Invalid or expired token")
#     st.stop()

# username, page = row

# st.title(f"Logged in as {username}")

# if page == "dashboard1":
#     st.title("User Dashboard 1")
#     st.write("This is your private dashboard.")
# elif page == "report2":
#     st.title("User Report 2")
#     st.write("This is your private report.")
# else:
#     st.title("Generic Page")
#     st.write("Your content here")
