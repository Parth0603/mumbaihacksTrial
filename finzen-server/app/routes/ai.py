from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from app.services.ai_recommendation import AIRecommendationService
from app.utils.jwt import decode_access_token
from app.config.database import get_database
from bson import ObjectId

router = APIRouter()

def get_user_from_token(authorization: Optional[str] = Header(None)):
    """Extract user ID from JWT token"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        token = authorization.split(" ")[1]
    except:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    return payload.get("sub")

@router.get("/recommendations")
async def get_recommendations(authorization: Optional[str] = Header(None)):
    """Get AI recommendations"""
    user_id = get_user_from_token(authorization)
    
    try:
        db = get_database()
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        recommendation = await AIRecommendationService.generate_recommendation(user_id, user)
        
        # Cache it
        await AIRecommendationService.cache_recommendation(user_id, recommendation)
        
        return recommendation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/spending-analysis")
async def get_spending_analysis(authorization: Optional[str] = Header(None)):
    """Get spending pattern analysis"""
    user_id = get_user_from_token(authorization)
    
    try:
        analysis = await AIRecommendationService.analyze_spending(user_id)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))