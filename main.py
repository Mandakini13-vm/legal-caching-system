from pathlib import Path
import os
import sqlite3
import hashlib
import secrets
import hmac

from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import FileResponse
from pydantic import BaseModel

from database import init_db, DB_PATH
from case_cache import CaseCache

app = FastAPI(title="Legal Case Management API")

init_db()

case_cache = CaseCache(
    DB_PATH,
    ttl=60,
    enabled=os.getenv("CACHE_ENABLED", "1") == "1"
)

sessions = {}


class SignupRequest(BaseModel):
    username: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class CaseUpdate(BaseModel):
    title: str
    status: str


@app.get("/")
def home():
    return FileResponse(
        Path(__file__).parent / "static" / "index.html"
    )


@app.get("/login")
def login_page():
    return FileResponse(
        Path(__file__).parent / "static" / "index.html"
    )


@app.get("/dashboard")
def dashboard_page():
    return FileResponse(
        Path(__file__).parent / "static" / "dashboard.html"
    )


@app.post("/auth/signup", status_code=201)
def signup(data: SignupRequest):
    username = data.username.strip()

    if not username or len(data.password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Username required and password must be at least 8 characters"
        )

    salt = secrets.token_bytes(16)
    password_hash = hashlib.scrypt(
        data.password.encode(),
        salt=salt,
        n=16384,
        r=8,
        p=1
    )

    stored_hash = salt.hex() + ":" + password_hash.hex()

    connection = sqlite3.connect(DB_PATH)
    try:
        connection.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, stored_hash)
        )
        connection.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )
    finally:
        connection.close()

    return {"message": "Account created successfully"}


@app.post("/auth/login")
def login(data: LoginRequest):
    connection = sqlite3.connect(DB_PATH)

    try:
        row = connection.execute(
            "SELECT password_hash FROM users WHERE username = ?",
            (data.username.strip(),)
        ).fetchone()
    finally:
        connection.close()

    if not row:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    try:
        salt_hex, stored_hex = row[0].split(":")
        entered_hash = hashlib.scrypt(
            data.password.encode(),
            salt=bytes.fromhex(salt_hex),
            n=16384,
            r=8,
            p=1
        )
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not hmac.compare_digest(entered_hash.hex(), stored_hex):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = secrets.token_urlsafe(32)
    sessions[token] = data.username.strip()

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer"
    }


@app.get("/auth/me")
def auth_me(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Login required")

    token = authorization[7:]
    username = sessions.get(token)

    if not username:
        raise HTTPException(status_code=401, detail="Invalid session")

    return {"username": username}


@app.get("/dashboard/data")
def dashboard_data(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Login required")

    token = authorization[7:]

    if token not in sessions:
        raise HTTPException(status_code=401, detail="Invalid session")

    case = case_cache.get_case(1)

    return {
        "total_cases": 1 if case else 0,
        "pending_cases": 1 if case and case["status"].lower() == "pending" else 0,
        "resolved_cases": 1 if case and case["status"].lower() == "resolved" else 0,
        "case": case,
        "cache": case_cache.stats()
    }


@app.get("/cases/{case_id}")
def get_case(case_id: int):
    case = case_cache.get_case(case_id)

    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")

    return case


@app.put("/cases/{case_id}")
def update_case(case_id: int, data: CaseUpdate):
    updated = case_cache.update_case(
        case_id,
        data.title,
        data.status
    )

    if not updated:
        raise HTTPException(status_code=404, detail="Case not found")

    return {"message": "Case updated successfully"}


@app.get("/cache/stats")
def cache_stats():
    return case_cache.stats()
