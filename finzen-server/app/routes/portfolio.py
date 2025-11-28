from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from app.services.portfolio import PortfolioService
from app.utils.jwt import decode_access_token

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

@router.get("/summary")
async def get_portfolio_summary(authorization: Optional[str] = Header(None)):
    """Get portfolio summary"""
    user_id = get_user_from_token(authorization)
    
    try:
        summary = await PortfolioService.get_portfolio_summary(user_id)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/performance")
async def get_portfolio_performance(
    authorization: Optional[str] = Header(None),
    period: str = "1m"
):
    """Get portfolio performance"""
    user_id = get_user_from_token(authorization)
    
    try:
        performance = await PortfolioService.get_performance_history(user_id)
        return {
            "period": period,
            **performance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/allocation")
async def get_portfolio_allocation(authorization: Optional[str] = Header(None)):
    """Get detailed portfolio allocation"""
    user_id = get_user_from_token(authorization)
    
    try:
        summary = await PortfolioService.get_portfolio_summary(user_id)
        return {
            "allocation": summary["portfolio_allocation"],
            "total_value": summary["total_current_value"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))