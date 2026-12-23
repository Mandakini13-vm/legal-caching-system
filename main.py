from pathlib import Path
import os
import sqlite3
import hashlib
import secrets

from fastapi import FastAPI, HTTPException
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


class SignupRequest(BaseModel):
    username: str
    password: str


class CaseUpdate(BaseModel):
    title: str
    status: str


@app.get("/")
def home():
    return {"message": "Legal Case Management API"}


@app.get("/login")
def login_page():
    page = Path(__file__).parent / "static" / "index.html"
    return FileResponse(page)


@app.post("/auth/signup", status_code=201)
def signup(data: SignupRequest):
    username = data.username.strip()

    if not username or len(data.password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Enter a username and a password of at least 8 characters."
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


@app.get("/cases/{case_id}")
def get_case(case_id: int):
    case = case_cache.get_case(case_id)

    if case is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    return case


@app.put("/cases/{case_id}")
def update_case(case_id: int, data: CaseUpdate):
    updated = case_cache.update_case(
        case_id,
        data.title,
        data.status
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    return {"message": "Case updated successfully"}


@app.get("/cache/stats")
def cache_stats():
    return case_cache.stats()