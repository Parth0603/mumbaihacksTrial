from fastapi import APIRouter, HTTPException, Header, status
from typing import Optional
from app.services.investment import InvestmentService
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

@router.get("/")
async def get_investments(authorization: Optional[str] = Header(None), status_filter: Optional[str] = None):
    """Get user investments"""
    user_id = get_user_from_token(authorization)
    
    try:
        investments = await InvestmentService.get_user_investments(user_id, status_filter)
        return {"total": len(investments), "investments": investments}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/")
async def create_investment(
    investment_data: dict,
    authorization: Optional[str] = Header(None)
):
    """Create new investment"""
    user_id = get_user_from_token(authorization)
    
    try:
        investment = await InvestmentService.create_investment(user_id, investment_data)
        return {"status": "created", "investment": investment}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/roundup-rules")
async def set_roundup_rules(
    rules_data: dict,
    authorization: Optional[str] = Header(None)
):
    """Set round-up rules"""
    user_id = get_user_from_token(authorization)
    
    try:
        rules = await InvestmentService.set_roundup_rules(user_id, rules_data)
        return {"status": "created", "rules": rules}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/roundup-rules")
async def get_roundup_rules(authorization: Optional[str] = Header(None)):
    """Get round-up rules"""
    user_id = get_user_from_token(authorization)
    
    try:
        rules = await InvestmentService.get_roundup_rules(user_id)
        return rules if rules else {}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommendations")
async def get_ai_recommendations(authorization: Optional[str] = Header(None)):
    """Get AI investment recommendations"""
    user_id = get_user_from_token(authorization)
    
    try:
        db = get_database()
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        recommendation = await AIRecommendationService.generate_recommendation(user_id, user)
        await AIRecommendationService.cache_recommendation(user_id, recommendation)
        
        return recommendation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))