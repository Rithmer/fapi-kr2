from fastapi import FastAPI, Header, Depends, Response, HTTPException
from pydantic import BaseModel, validator
from datetime import datetime

app = FastAPI()


class CommonHeaders(BaseModel):
    user_agent: str
    accept_language: str

    @validator("accept_language")
    @classmethod
    def validate_accept_language(cls, v: str):
        if "," not in v and ";" not in v:
            raise ValueError("Invalid Accept-Language format")
        return v


def extract_headers(
    user_agent: str = Header(..., alias="User-Agent"),
    accept_language: str = Header(..., alias="Accept-Language")
) -> CommonHeaders:
    try:
        return CommonHeaders(user_agent=user_agent, accept_language=accept_language)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/headers")
async def headers(data: CommonHeaders = Depends(extract_headers)):
    return data.dict()


@app.get("/info")
async def info(response: Response, data: CommonHeaders = Depends(extract_headers)):
    response.headers["X-Server-Time"] = datetime.now().isoformat()
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": data.dict()
    }