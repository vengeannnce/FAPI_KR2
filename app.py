from fastapi import FastAPI, HTTPException, Response, Cookie, Form, Header
from models import UserCreate, Product, CommonHeaders
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import uuid
import time
from datetime import datetime

# --- Данные ---
sample_products = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99},
]

fake_users_db = {
    "user123": {
        "username": "user123", 
        "password": "password123",
        "user_id": str(uuid.uuid4())
    },
    "admin": {
        "username": "admin", 
        "password": "admin123",
        "user_id": str(uuid.uuid4())
    },
}

# --- Конфигурация сессий ---
SECRET_KEY = "my-super-secret-key-change-in-production"
serializer = URLSafeTimedSerializer(SECRET_KEY)

SESSION_MAX_AGE = 300  # 5 минут
SESSION_RENEW_THRESHOLD = 180  # 3 минуты

# --- Вспомогательные функции ---
def create_session_token(user_id: str) -> str:
    timestamp = int(time.time())
    data = {"user_id": user_id, "timestamp": timestamp}
    return serializer.dumps(data)

def verify_session_token(token: str) -> dict | None:
    try:
        data = serializer.loads(token, max_age=SESSION_MAX_AGE)
        return data
    except (BadSignature, SignatureExpired):
        return None

app = FastAPI()

# Задание 3.1
@app.post('/create_user')
async def create_user(user: UserCreate):
    return user

# Задание 3.2
@app.get("/products/search")
async def search_products(keyword: str, category: str | None = None, limit: int = 10):
    results = []
    for product in sample_products:
        if keyword.lower() in product["name"].lower():
            if category is None or product["category"] == category:
                results.append(product)
    return results[:limit]

@app.get('/product/{product_id}')
async def get_product(product_id: int):
    for product in sample_products:
        if product['product_id'] == product_id:
            return product
    raise HTTPException(status_code=404, detail="Product not found")

# Задание 5.3
@app.post('/login')
async def login(
    username: str = Form(...),
    password: str = Form(...),
    response: Response = None
):
    if username not in fake_users_db:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if fake_users_db[username]["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_id = fake_users_db[username]["user_id"]
    session_token = create_session_token(user_id)
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=SESSION_MAX_AGE,
        secure=False
    )
    
    return {"message": "Login successful", "username": username}

@app.get("/profile")
async def get_profile(
    session_token: str | None = Cookie(None),
    response: Response = None
):
    if session_token is None:
        raise HTTPException(status_code=401, detail="Session expired")
    
    data = verify_session_token(session_token)
    if data is None:
        raise HTTPException(status_code=401, detail="Session expired")
    
    old_timestamp = data.get("timestamp")
    user_id = data.get("user_id")

    current_time = int(time.time())
    time_elapsed = current_time - old_timestamp
    
    if time_elapsed >= SESSION_RENEW_THRESHOLD and time_elapsed < SESSION_MAX_AGE:
        new_token = create_session_token(user_id)
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            max_age=SESSION_MAX_AGE,
            secure=False
        )
    
    for user in fake_users_db.values():
        if user["user_id"] == user_id:
            return {
                "username": user["username"],
                "user_id": user_id,
                "status": "authenticated",
                "session_extended": time_elapsed >= SESSION_RENEW_THRESHOLD
            }
    
    raise HTTPException(status_code=401, detail="User not found")

# Задание 5.4 & 5.5
@app.get("/headers")
async def get_headers(headers: CommonHeaders = Header()):
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }

# Задание 5.5
@app.get("/info")
async def get_info(headers: CommonHeaders = Header(), response: Response = None):
    response.headers["X-Server-Time"] = datetime.now().isoformat()
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }