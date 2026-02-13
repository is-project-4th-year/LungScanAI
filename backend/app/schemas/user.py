"""
Pydantic schemas for user authentication
"""

from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    """Schema for user registration"""
    username: str
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    specialty: Optional[str] = None  # Optional, not required
    phone: Optional[str] = None
    is_admin: Optional[bool] = False  # Allow users to register as admin or clinician

class UserLogin(BaseModel):
    """Schema for user login"""
    username: str  # Can be username or email
    password: str

class UserResponse(BaseModel):
    """Schema for user response (without password)"""
    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    specialty: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool
    is_admin: bool
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    """Schema for JWT token response"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

