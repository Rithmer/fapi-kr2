from fastapi import FastAPI
from pydantic import BaseModel, EmailStr, Field
from typing import Optional

app = FastAPI()


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Имя пользователя")
    email: EmailStr = Field(..., description="Валидный email")
    age: Optional[int] = Field(None, ge=1, description="Возраст ≥ 1")
    is_subscribed: Optional[bool] = Field(None, description="Подписка на рассылку")


@app.post("/create_user", response_model=UserCreate)
async def create_user(user: UserCreate):
    return user