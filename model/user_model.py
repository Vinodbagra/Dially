from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    userID: str
    name: str
    emailID: Optional[EmailStr] = None

class UserRegister(BaseModel):
    name: str = Field(..., description="User's full name")
    emailID: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=8, description="User's password (minimum 8 characters)")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "John Doe",
                "emailID": "john@example.com", 
                "password": "strongpassword123"
            }
        }
    )

class UserInDB(BaseModel):
    userID: str
    password: Optional[bytes] = None
    name: str
    emailID: Optional[EmailStr] = None  # Email can be null for GitHub users
    userCreatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    lastLoginAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    profilePicture: Optional[str] = None
    # github_id: Optional[int] = None
    # github_login: Optional[str] = None
    # github_avatar_url: Optional[str] = None
    # github_email: Optional[str] = None

    model_config = {"arbitrary_types_allowed": True}
    
class UserLogin(BaseModel):
    emailID: EmailStr = Field(..., description="User's registered email address")
    password: str = Field(..., description="User's password")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"emailID": "john@example.com", "password": "strongpassword"}
        }
    )

class UserResponse(BaseModel):
    userID: str
    name: str
    emailID: EmailStr
    userCreatedAt: datetime
    lastLoginAt: datetime
    profilePicture: Optional[str] = None

    model_config = {"arbitrary_types_allowed": True}

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse