from pydantic import BaseModel, EmailStr, HttpUrl
from typing import Optional
from ninja import Schema

class RegisterIn(Schema):
    email: str
    password: str
    first_name: str
    last_name: str
    role: str
    nim_nip: Optional[str] = ""
    bio: Optional[str] = ""
    linkedin_url: Optional[str] = ""
    github_url: Optional[str] = ""

class LoginIn(Schema):
    email: str
    password: str

class TokenOut(Schema):
    access: str
    refresh: str
    role: str
    email: str

class UserOut(Schema):
    id: int
    email: str
    first_name: str
    last_name: str
    role: str
    nim_nip: str
    bio: str
    linkedin_url: str
    github_url: str
    avatar: Optional[str] = None

class MessageOut(Schema):
    message: str
