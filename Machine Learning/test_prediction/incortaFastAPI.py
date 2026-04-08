from fastapi import FastAPI, HTTPException, Response, Request
from fastapi.responses import RedirectResponse
import jwt
import datetime
import secrets
import sqlite3
import os

SECRET = "super-secret-key"
app = FastAPI()

DB_PATH = "users.db"
STREAMLIT_URL = "http://localhost:8501"

USERS = {
    "alice": "alice123",
    "bob": "bob123"
}

def create_token(username: str):
    payload = {
        "sub": username,
        "exp": datetime.datetime.now() + datetime.timedelta(minutes=30)
    }
    return jwt.encode(payload, SECRET, algorithm="HS256")

def verify_token(token: str):
    try:
        return jwt.decode(token, SECRET, algorithms=["HS256"])
    except:
        return None
    

PAGES_DIR = "pages2"
os.makedirs(PAGES_DIR, exist_ok=True)

@app.get("/create-page")
def create_page(pagename: str, desc: str):
    if not pagename.isidentifier():
        raise HTTPException(status_code=400, detail="Invalid page name. Use letters/numbers/underscore only.")

    file_path = os.path.join(PAGES_DIR, f"{pagename}.py")

    if os.path.exists(file_path):
        raise HTTPException(status_code=400, detail="Page already exists!")

    code = f"""import streamlit as st

st.title("Hello {pagename}")
st.write("{desc}")
"""

    with open(file_path, "w") as f:
        f.write(code)

    return {"status": "success", "message": f"Page {pagename}.py created!", "path": file_path}
    
# @app.get("/go-to-streamlit")
# def login(user: str, password: str, response: Response):
#     if user not in USERS or USERS[user] != password:
#         raise HTTPException(status_code=401, detail="Invalid credentials")

#     token = create_token(user)
#     user = user or ""
#     response.set_cookie(key="auth_token", value=token, httponly=True)
#     return RedirectResponse(f"http://localhost:8501/?token={token}&user={user}")

# @app.get("/verify")
# def verify(request: Request):
#     auth_header = request.headers.get("Authorization")
#     if not auth_header or not auth_header.startswith("Bearer "):
#         raise HTTPException(status_code=401, detail="Missing token")
#     token = auth_header.split(" ")[1]

#     data = verify_token(token)
#     if not data:
#         raise HTTPException(status_code=401, detail="Unauthorized")
#     return {"ok": True, "user": data["sub"]}

@app.get("/go-to-streamlit")
def go_to_streamlit(pagename: str):
    # conn = sqlite3.connect(DB_PATH)
    # cur = conn.cursor()

    # cur.execute("SELECT id FROM users WHERE username=?", (username,))
    # row = cur.fetchone()
    # if not row:
    #     conn.close()
    #     raise HTTPException(status_code=404, detail="User not found")

    # token = secrets.token_urlsafe(16)
    # cur.execute("UPDATE users SET token=? WHERE username=?", (token, username))
    # conn.commit()
    # conn.close()

    return RedirectResponse(url=f"{STREAMLIT_URL}/?pagename={pagename}")
