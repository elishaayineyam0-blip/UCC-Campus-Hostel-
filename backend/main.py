from fastapi import FastAPI, Form, UploadFile, File
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import sqlite3
import os

app = FastAPI()

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads folder
if not os.path.exists("images"):
    os.makedirs("images")

# Mount static files (frontend)
app.mount("/frontend", StaticFiles(directory="../frontend"), name="frontend")
app.mount("/images", StaticFiles(directory="images"), name="images")

@app.get("/")
def read_root():
    return FileResponse("../frontend/index.html")

# ------------------- DATABASE -------------------
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS hostels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT,
            image1 TEXT,
            image2 TEXT,
            contact TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

create_tables()

# ------------------- API ENDPOINTS -------------------

@app.post("/api/add_hostel")
async def add_hostel(
    name: str = Form(...),
    location: str = Form(...),
    contact: str = Form(...),
    image1: UploadFile = File(...),
    image2: UploadFile = File(...)
):
    image1_path = f"images/{image1.filename}"
    image2_path = f"images/{image2.filename}"

    with open(image1_path, "wb") as f:
        f.write(await image1.read())
    with open(image2_path, "wb") as f:
        f.write(await image2.read())

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO hostels (name, location, image1, image2, contact) VALUES (?, ?, ?, ?, ?)",
        (name, location, image1_path, image2_path, contact)
    )
    conn.commit()
    conn.close()
    return {"message": "Hostel added successfully"}

@app.get("/api/hostels")
def list_hostels():
    conn = get_db_connection()
    hostels = conn.execute("SELECT * FROM hostels").fetchall()
    conn.close()
    return [dict(row) for row in hostels]

@app.post("/api/login")
def login(username: str = Form(...), password: str = Form(...)):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
    conn.close()
    if user:
        return {"success": True, "message": "Login successful"}
    return {"success": False, "message": "Invalid credentials"}
