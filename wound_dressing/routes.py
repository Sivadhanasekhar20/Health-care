"""Wound dressing API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import get_db
from database.models import User, WoundPrediction
from auth.utils import get_current_user
from wound_dressing.schemas import (
    WoundPredictRequest, WoundPredictResponse,
    WoundOptimizeRequest, WoundOptimizeResponse,
    WoundHistoryItem,
)
from wound_dressing import model as wound_model

router = APIRouter(prefix="/api/wound", tags=["Wound Dressing"])


@router.post("/predict", response_model=WoundPredictResponse)
async def predict_wound(
    req: WoundPredictRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Predict wound dressing film properties."""
    valid_types = ["alginate", "chitosan", "cellulose"]
    if req.polymer_type.lower() not in valid_types:
        raise HTTPException(status_code=400, detail=f"polymer_type must be one of {valid_types}")

    result = wound_model.predict(
        polymer_type=req.polymer_type,
        polymer_ratio=req.polymer_ratio,
        plasticizer_content=req.plasticizer_content,
        film_thickness=req.film_thickness,
    )

    # Save to database
    pred = WoundPrediction(
        user_id=current_user.id,
        polymer_type=req.polymer_type,
        polymer_ratio=req.polymer_ratio,
        plasticizer_content=req.plasticizer_content,
        film_thickness=req.film_thickness,
        mechanical_strength=result["mechanical_strength"],
        swelling_ratio=result["swelling_ratio"],
        degradation_rate=result["degradation_rate"],
        is_optimized=0,
    )
    db.add(pred)
    await db.flush()

    return WoundPredictResponse(**result)


@router.post("/optimize", response_model=WoundOptimizeResponse)
async def optimize_wound(
    req: WoundOptimizeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Find optimal wound dressing formulation."""
    if req.polymer_type and req.polymer_type.lower() not in ["alginate", "chitosan", "cellulose"]:
        raise HTTPException(status_code=400, detail="Invalid polymer type")

    result = wound_model.optimize(
        polymer_type=req.polymer_type,
        target=req.target,
    )

    # Save best result to DB
    best = result["best_formulation"]
    pred = WoundPrediction(
        user_id=current_user.id,
        polymer_type=best["polymer_type"],
        polymer_ratio=best["polymer_ratio"],
        plasticizer_content=best["plasticizer_content"],
        film_thickness=best["film_thickness"],
        mechanical_strength=best["mechanical_strength"],
        swelling_ratio=best["swelling_ratio"],
        degradation_rate=best["degradation_rate"],
        is_optimized=1,
    )
    db.add(pred)
    await db.flush()

    return WoundOptimizeResponse(**result)


@router.get("/history", response_model=list[WoundHistoryItem])
async def wound_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user's wound prediction history."""
    result = await db.execute(
        select(WoundPrediction)
        .where(WoundPrediction.user_id == current_user.id)
        .order_by(WoundPrediction.created_at.desc())
        .limit(50)
    )
    predictions = result.scalars().all()
    return [
        WoundHistoryItem(
            id=p.id,
            polymer_type=p.polymer_type,
            polymer_ratio=p.polymer_ratio,
            plasticizer_content=p.plasticizer_content,
            film_thickness=p.film_thickness,
            mechanical_strength=p.mechanical_strength,
            swelling_ratio=p.swelling_ratio,
            degradation_rate=p.degradation_rate,
            is_optimized=bool(p.is_optimized),
            created_at=p.created_at.isoformat() if p.created_at else "",
        )
        for p in predictions
    ]
