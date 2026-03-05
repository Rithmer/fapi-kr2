from fastapi import FastAPI, HTTPException, Request, Response, Depends
from pydantic import BaseModel
from itsdangerous import URLSafeTimedSerializer, BadSignature
import uuid

app = FastAPI()

SECRET = "super-secret-key"
serializer = URLSafeTimedSerializer(SECRET)

FAKE_USERS = {"alice": "secret123"}


class LoginData(BaseModel):
    username: str
    password: str


def get_current_user(request: Request):

    token = request.cookies.get("session_token")

    if not token:
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        data = serializer.loads(token)

        return {"user_id": data["user_id"]}

    except BadSignature:
        raise HTTPException(status_code=401, detail="Invalid session")


@app.post("/login")
async def login(data: LoginData, response: Response):

    if FAKE_USERS.get(data.username) != data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id = str(uuid.uuid4())

    signed = serializer.dumps({"user_id": user_id})

    response.set_cookie(
        key="session_token",
        value=signed,
        httponly=True,
        secure=False,
        max_age=3600,
    )

    return {"message": "Logged in", "user_id": user_id}


@app.get("/profile")
async def profile(current=Depends(get_current_user)):
    return {"profile": current}