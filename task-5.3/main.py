from fastapi import FastAPI, Request, Response, HTTPException, Form
from itsdangerous import Signer, BadSignature
from pydantic import BaseModel
import time
import uuid

app = FastAPI()

SECRET = "very-secret"
signer = Signer(SECRET)

MAX_AGE = 300
RENEW_THRESHOLD = 180

FAKE_USERS = {"alice": "secret123"}


class LoginData(BaseModel):
    username: str
    password: str

def parse_session_cookie(cookie: str):
    try:
        unsigned = signer.unsign(cookie).decode()
        user_id, ts_str = unsigned.split(".")
        last_active = float(ts_str)
        return user_id, last_active
    except (BadSignature, ValueError):
        raise HTTPException(status_code=401, detail="Invalid session")

@app.post("/login")
async def login(
    response: Response,
    username: str = Form(None),
    password: str = Form(None),
    data: LoginData = None
):

    if data:
        username = data.username
        password = data.password

    if FAKE_USERS.get(username) != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id = str(uuid.uuid4())
    now = time.time()
    payload = f"{user_id}.{int(now)}" 
    signed_cookie = signer.sign(payload).decode()

    response.set_cookie(
        "session_token",
        signed_cookie,
        httponly=True,
        secure=False,
        max_age=MAX_AGE
    )
    return {"message": "Logged in"}

@app.get("/profile")
async def profile(request: Request, response: Response):
    cookie = request.cookies.get("session_token")
    if not cookie:
        raise HTTPException(status_code=401, detail="Unauthorized")

    user_id, last_active = parse_session_cookie(cookie)
    now = time.time()
    elapsed = now - last_active

    if elapsed > MAX_AGE:
        raise HTTPException(status_code=401, detail="Session expired")

    if RENEW_THRESHOLD <= elapsed <= MAX_AGE:
        new_payload = f"{user_id}.{now}"
        new_cookie = signer.sign(new_payload).decode()
        response.set_cookie(
            "session_token",
            new_cookie,
            httponly=True,
            secure=False,
            max_age=MAX_AGE
        )

    return {"user_id": user_id}