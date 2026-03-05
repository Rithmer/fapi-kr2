from fastapi import FastAPI, HTTPException, Response, Request, Depends
from pydantic import BaseModel
import uuid

app = FastAPI()

class LoginData(BaseModel):
    username: str
    password: str


valid_tokens = {}


def get_current_user(request: Request):
    token = request.cookies.get("session_token")

    if not token or token not in valid_tokens:
        raise HTTPException(status_code=401, detail="Unauthorized")

    return {"username": valid_tokens[token]}


@app.post("/login")
async def login(data: LoginData, response: Response):

    if data.password != "password123":
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = str(uuid.uuid4())

    valid_tokens[token] = data.username

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=False,
        max_age=3600,
    )

    return {"message": "Logged in"}


@app.get("/user")
async def get_user_profile(current_user=Depends(get_current_user)):
    return current_user