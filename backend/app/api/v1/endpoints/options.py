from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas.option import OptionFilterRequest, OptionCandidateResponse
from app.services.scanner_service import scanner_service
from app.models.option import OptionCandidate

router = APIRouter()


@router.post("/scan")
async def scan_options(
    request: OptionFilterRequest,
    db: Session = Depends(get_db)
):
    """扫描期权"""
    try:
        filter_criteria = {
            "option_type": request.option_type,
            "min_dte": request.min_dte,
            "max_dte": request.max_dte,
            "min_volume": request.min_volume,
            "min_open_interest": request.min_open_interest,
            "min_iv": getattr(request, 'min_iv', 0.0),
            "max_iv": getattr(request, 'max_iv', 2.0)
        }
        
        candidates = await scanner_service.scan_options(
            request.symbols,
            filter_criteria
        )
        
        return {
            "success": True,
            "count": len(candidates),
            "candidates": candidates
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/candidates", response_model=List[OptionCandidateResponse])
def get_candidates(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取期权候选列表"""
    candidates = db.query(OptionCandidate)\
        .order_by(OptionCandidate.created_at.desc())\
        .limit(limit)\
        .all()
    return candidates


@router.get("/candidates/{candidate_id}", response_model=OptionCandidateResponse)
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    """获取单个期权候选"""
    candidate = db.query(OptionCandidate)\
        .filter(OptionCandidate.id == candidate_id)\
        .first()
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    return candidate
