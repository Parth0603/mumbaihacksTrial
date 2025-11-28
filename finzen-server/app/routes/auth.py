from fastapi import APIRouter, HTTPException, Depends, status, Header
from app.controllers.auth import AuthController
from app.schemas.user import UserCreate, UserLogin, OTPRequest, OTPVerify, TokenResponse
from app.utils.jwt import decode_access_token
from typing import Optional

router = APIRouter()

def get_current_user(token: Optional[str] = None):
    """Dependency to get current user from JWT"""
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    return payload.get("sub")

@router.post("/signup", response_model=TokenResponse)
async def signup(user_data: UserCreate):
    """Register a new user"""
    result = await AuthController.signup(user_data)
    if "error" in result:
        raise HTTPException(status_code=result["status"], detail=result["error"])
    return {
        "access_token": result["access_token"],
        "token_type": result["token_type"],
        "user": result["user"]
    }

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Login user"""
    result = await AuthController.login(credentials)
    if "error" in result:
        raise HTTPException(status_code=result["status"], detail=result["error"])
    return {
        "access_token": result["access_token"],
        "token_type": result["token_type"],
        "user": result["user"]
    }

@router.post("/send-otp")
async def send_otp(phone_request: OTPRequest):
    """Send OTP to phone"""
    result = await AuthController.send_otp(phone_request)
    if "error" in result:
        raise HTTPException(status_code=result["status"], detail=result["error"])
    return {
        "message": result["message"],
        "expires_in": result["expires_in"]
    }

@router.post("/verify-otp")
async def verify_otp(otp_data: OTPVerify):
    """Verify OTP"""
    result = await AuthController.verify_otp(otp_data)
    if "error" in result:
        raise HTTPException(status_code=result["status"], detail=result["error"])
    return {
        "kyc_verified": result["kyc_verified"],
        "message": result["message"]
    }

@router.get("/profile")
async def get_profile(authorization: Optional[str] = Header(None)):
    """Get user profile"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Extract token from "Bearer {token}"
    try:
        token = authorization.split(" ")[1]
    except:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_id = payload.get("sub")
    result = await AuthController.get_profile(user_id)
    
    if "error" in result:
        raise HTTPException(status_code=result["status"], detail=result["error"])
    
    return result["user"]