<<<<<<< HEAD
from fastapi import FastAPI, HTTPException, Depends,Header
from passlib.context import CryptContext
from jose import jwt,JWTError
from datetime import datetime, timedelta
from deep_translator import GoogleTranslator
from pydantic import BaseModel ,constr
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import mysql.connector
from fastapi import Request
import requests
import os  
from fastapi import Query
from gtts import gTTS
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
templates = Jinja2Templates(directory=os.path.join(os.getcwd(), "templates"))
from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="static"), name="static")
# 🔐 Security
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
SECRET_KEY = "your_secret_key"
ALGORITHM="HS256"

def get_current_user(token: str = Header(...)):
    """Decode JWT token and return user_id"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return int(user_id)#ensure its an int
    except (JWTError,ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")

# ---------------- Database ----------------

# 🗄️ Database connection
def get_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.getenv("DB_PASSWORD"),
            database="translation_app"
        )
    except Exception as e:
        print("DB connection error:", e)
        raise HTTPException(status_code=500, detail="Database connection failed")
# 📦 Models
class User(BaseModel):
    username: str
    email: str
    password: constr(max_length=72 )

class Login(BaseModel):

    email: str
    password: str

class TranslateRequest(BaseModel):
    text: str
    target: str


class Message(BaseModel):
    user_id: int
    text: str
    target_lang: str


# 🔐 Hash password
def hash(password):
    return pwd_context.hash(password[:72])

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)


# 🧑 Register

@app.get("/test")
def test():
    return {"message": "working"} 
@app.get("/check")
def check():
    return {"status": "ok"}

@app.post("/register")
def register(user: User):
    db = get_db()
    cursor = db.cursor()

    hashed_pw = hash(user.password)

    cursor.execute(
        "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
        (user.username, user.email, hashed_pw)
    )
    db.commit()

    # ✅ CREATE TOKEN AFTER REGISTER
    token = jwt.encode(
        {"user_id": cursor.lastrowid, "exp": datetime.utcnow() + timedelta(hours=1)},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "message": "User registered successfully",
        "token": token
    }

# 🔑 Login
@app.post("/login")
def login(data: Login):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT id, password FROM users WHERE email=%s", (data.email,))
    user = cursor.fetchone()

    if not user or not verify_password(data.password, user[1]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = jwt.encode(
        {"user_id": user[0], "exp": datetime.utcnow() + timedelta(hours=1)},
        SECRET_KEY,
        algorithm=ALGORITHM   
    )

    return {"token": token}

#login route
@app.get("/login-page", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
    request,
    "login.html",
    {"request": request}
)   
    
#signup route
@app.get("/signup-page", response_class=HTMLResponse)
def signup_page(request: Request):
    return templates.TemplateResponse(
    request,
    "signup.html",
    {"request": request}
)
    
 # dashboard route
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
    request,
    "dashboard.html",
    {"request": request}
)

@app.get("/translator", response_class=HTMLResponse)
def translator_page(request: Request):
    return templates.TemplateResponse(
        request,
        "translator.html",
        {"request": request}
    )
#🌍 Translate + Chat (Production-ready)
@app.post("/translate")
def translate(req: TranslateRequest):
    try:
        translated = GoogleTranslator(
            source='auto',
            target=req.target
        ).translate(req.text)

        return {
            "original": req.text,
            "translated": translated
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/speak")
def speak(text: str, lang: str = "en"):
    try:
        file_path = "output.mp3"

        tts = gTTS(text=text, lang=lang)
        tts.save(file_path)

        return FileResponse(file_path, media_type="audio/mpeg")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 📜 Get chat history with pagination
@app.get("/history")
def get_history(
    user_id: int = Depends(get_current_user),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max number of records to return")
):
    """
    Returns user's chat history with pagination.
    - skip: how many records to skip (offset)
    - limit: max records to return
    """
    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "SELECT message, translated, timestamp "
            "FROM chats "
            "WHERE user_id=%s "
            "ORDER BY timestamp DESC "
            "LIMIT %s OFFSET %s",
            (user_id, limit, skip)
        )
        data = cursor.fetchall()
        history = [{"message": m, "translated": t, "timestamp": ts} for m, t, ts in data]

        # Optional: total count for frontend pagination
        cursor.execute("SELECT COUNT(*) FROM chats WHERE user_id=%s", (user_id,))
        total = cursor.fetchone()[0]

        return {
            "history": history,
            "total": total,
            "skip": skip,
            "limit": limit
        }

    except Exception as e:
        print("Error in /history:", e)
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        cursor.close()
=======
from fastapi import FastAPI, HTTPException, Depends,Header
from passlib.context import CryptContext
from jose import jwt,JWTError
from datetime import datetime, timedelta
from deep_translator import GoogleTranslator
from pydantic import BaseModel ,constr
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import mysql.connector
from fastapi import Request
import requests
import os  
from fastapi import Query
from gtts import gTTS
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
templates = Jinja2Templates(directory=os.path.join(os.getcwd(), "templates"))
from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="static"), name="static")
# 🔐 Security
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
SECRET_KEY = "your_secret_key"
ALGORITHM="HS256"

def get_current_user(token: str = Header(...)):
    """Decode JWT token and return user_id"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return int(user_id)#ensure its an int
    except (JWTError,ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")

# ---------------- Database ----------------

# 🗄️ Database connection
def get_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.getenv("DB_PASSWORD"),
            database="translation_app"
        )
    except Exception as e:
        print("DB connection error:", e)
        raise HTTPException(status_code=500, detail="Database connection failed")
# 📦 Models
class User(BaseModel):
    username: str
    email: str
    password: constr(max_length=72 )

class Login(BaseModel):

    email: str
    password: str

class TranslateRequest(BaseModel):
    text: str
    target: str


class Message(BaseModel):
    user_id: int
    text: str
    target_lang: str


# 🔐 Hash password
def hash(password):
    return pwd_context.hash(password[:72])

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)


# 🧑 Register

@app.get("/test")
def test():
    return {"message": "working"} 
@app.get("/check")
def check():
    return {"status": "ok"}

@app.post("/register")
def register(user: User):
    db = get_db()
    cursor = db.cursor()

    hashed_pw = hash(user.password)

    cursor.execute(
        "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
        (user.username, user.email, hashed_pw)
    )
    db.commit()

    # ✅ CREATE TOKEN AFTER REGISTER
    token = jwt.encode(
        {"user_id": cursor.lastrowid, "exp": datetime.utcnow() + timedelta(hours=1)},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "message": "User registered successfully",
        "token": token
    }

# 🔑 Login
@app.post("/login")
def login(data: Login):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT id, password FROM users WHERE email=%s", (data.email,))
    user = cursor.fetchone()

    if not user or not verify_password(data.password, user[1]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = jwt.encode(
        {"user_id": user[0], "exp": datetime.utcnow() + timedelta(hours=1)},
        SECRET_KEY,
        algorithm=ALGORITHM   
    )

    return {"token": token}

#login route
@app.get("/login-page", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
    request,
    "login.html",
    {"request": request}
)   
    
#signup route
@app.get("/signup-page", response_class=HTMLResponse)
def signup_page(request: Request):
    return templates.TemplateResponse(
    request,
    "signup.html",
    {"request": request}
)
    
 # dashboard route
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
    request,
    "dashboard.html",
    {"request": request}
)

@app.get("/translator", response_class=HTMLResponse)
def translator_page(request: Request):
    return templates.TemplateResponse(
        request,
        "translator.html",
        {"request": request}
    )
#🌍 Translate + Chat (Production-ready)
@app.post("/translate")
def translate(req: TranslateRequest):
    try:
        translated = GoogleTranslator(
            source='auto',
            target=req.target
        ).translate(req.text)

        return {
            "original": req.text,
            "translated": translated
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/speak")
def speak(text: str, lang: str = "en"):
    try:
        file_path = "output.mp3"

        tts = gTTS(text=text, lang=lang)
        tts.save(file_path)

        return FileResponse(file_path, media_type="audio/mpeg")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 📜 Get chat history with pagination
@app.get("/history")
def get_history(
    user_id: int = Depends(get_current_user),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max number of records to return")
):
    """
    Returns user's chat history with pagination.
    - skip: how many records to skip (offset)
    - limit: max records to return
    """
    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "SELECT message, translated, timestamp "
            "FROM chats "
            "WHERE user_id=%s "
            "ORDER BY timestamp DESC "
            "LIMIT %s OFFSET %s",
            (user_id, limit, skip)
        )
        data = cursor.fetchall()
        history = [{"message": m, "translated": t, "timestamp": ts} for m, t, ts in data]

        # Optional: total count for frontend pagination
        cursor.execute("SELECT COUNT(*) FROM chats WHERE user_id=%s", (user_id,))
        total = cursor.fetchone()[0]

        return {
            "history": history,
            "total": total,
            "skip": skip,
            "limit": limit
        }

    except Exception as e:
        print("Error in /history:", e)
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        cursor.close()
>>>>>>> e9b0224d6f3d3b452c409ae6560ada51b5c68955
        db.close()