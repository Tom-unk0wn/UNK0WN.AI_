from pydantic import BaseModel, EmailStr, Field

class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=16000)
    conversation_id: int | None = None

class MemoryIn(BaseModel):
    content: str = Field(min_length=3, max_length=1200)

class ImageIn(BaseModel):
    prompt: str = Field(min_length=3, max_length=5000)

class AutomationIn(BaseModel):
    task: str = Field(min_length=3, max_length=5000)

class CodeIn(BaseModel):
    code: str = Field(min_length=1, max_length=20000)
    language: str = Field(default="python", max_length=30)

class RunCodeIn(BaseModel):
    code: str = Field(min_length=1, max_length=12000)
    language: str = Field(default="python", pattern="^python$")
