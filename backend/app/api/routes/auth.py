from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any
# In production, use Supabase Admin Client or PyJWT for auth validation
# from supabase import create_client, Client

router = APIRouter()

class UserRegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str

class UserLoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

@router.post("/register", response_model=TokenResponse)
async def register_user(request: UserRegisterRequest):
    """
    Register a new user. In a real environment, this proxies to Supabase GoTrue.
    """
    # Mocking successful registration
    return TokenResponse(
        access_token="mock_jwt_token_for_phase4",
        user={"email": request.email, "full_name": request.full_name, "id": "mock-uuid"}
    )

@router.post("/login", response_model=TokenResponse)
async def login_user(request: UserLoginRequest):
    """
    Authenticates a user via Supabase and returns a JWT.
    """
    # Mocking successful login
    if request.email == "admin@resume.ai":
        return TokenResponse(
            access_token="mock_jwt_token_for_phase4",
            user={"email": request.email, "role": "admin"}
        )
    return TokenResponse(
        access_token="mock_jwt_token_for_phase4",
        user={"email": request.email, "role": "user"}
    )

@router.post("/magic-link")
async def send_magic_link(email: str):
    """
    Sends a passwordless login link via email.
    """
    return {"status": "success", "message": "Magic link sent."}
