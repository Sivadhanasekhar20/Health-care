"""Cardiac fibrosis API routes."""
import json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import get_db
from database.models import User, CardiacPrediction
from auth.utils import get_current_user
from cardiac_fibrosis.schemas import (
    CardiacPredictRequest, CardiacPredictResponse, CardiacHistoryItem,
)
from cardiac_fibrosis import model as cardiac_model

router = APIRouter(prefix="/api/cardiac", tags=["Cardiac Fibrosis"])


# =========================
# Predict (structured data)
# =========================
@router.post("/predict", response_model=CardiacPredictResponse)
async def predict_cardiac(
    req: CardiacPredictRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = cardiac_model.predict(
        collagen_volume_fraction=req.collagen_volume_fraction,
        tgf_beta=req.tgf_beta,
        mmp2_level=req.mmp2_level,
        timp1_level=req.timp1_level,
        arsenic_exposure_years=req.arsenic_exposure_years,
        ejection_fraction=req.ejection_fraction,
        lv_mass_index=req.lv_mass_index,
        e_a_ratio=req.e_a_ratio,
    )

    pred = CardiacPrediction(
        user_id=current_user.id,
        collagen_volume_fraction=req.collagen_volume_fraction,
        tgf_beta=req.tgf_beta,
        mmp2_level=req.mmp2_level,
        timp1_level=req.timp1_level,
        arsenic_exposure_years=req.arsenic_exposure_years,
        ejection_fraction=req.ejection_fraction,
        lv_mass_index=req.lv_mass_index,
        e_a_ratio=req.e_a_ratio,
        risk_level=result["risk_level"],
        confidence_score=result["confidence_score"],
        feature_importances=json.dumps(result["feature_importances"]),
        image_used=0,
    )
    db.add(pred)
    await db.flush()

    return CardiacPredictResponse(**result)


# =========================
# Predict with image
# =========================
@router.post("/predict-with-image", response_model=CardiacPredictResponse)
async def predict_cardiac_with_image(
    collagen_volume_fraction: float = Form(...),
    tgf_beta: float = Form(...),
    mmp2_level: float = Form(...),
    timp1_level: float = Form(...),
    arsenic_exposure_years: float = Form(...),
    ejection_fraction: float = Form(...),
    lv_mass_index: float = Form(...),
    e_a_ratio: float = Form(...),
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    image_bytes = await image.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image too large (max 10MB)")

    try:
        img_features = cardiac_model.extract_image_features(image_bytes)
    except Exception:
        img_features = None

    result = cardiac_model.predict(
        collagen_volume_fraction=collagen_volume_fraction,
        tgf_beta=tgf_beta,
        mmp2_level=mmp2_level,
        timp1_level=timp1_level,
        arsenic_exposure_years=arsenic_exposure_years,
        ejection_fraction=ejection_fraction,
        lv_mass_index=lv_mass_index,
        e_a_ratio=e_a_ratio,
        image_features=img_features,
    )

    pred = CardiacPrediction(
        user_id=current_user.id,
        collagen_volume_fraction=collagen_volume_fraction,
        tgf_beta=tgf_beta,
        mmp2_level=mmp2_level,
        timp1_level=timp1_level,
        arsenic_exposure_years=arsenic_exposure_years,
        ejection_fraction=ejection_fraction,
        lv_mass_index=lv_mass_index,
        e_a_ratio=e_a_ratio,
        risk_level=result["risk_level"],
        confidence_score=result["confidence_score"],
        feature_importances=json.dumps(result["feature_importances"]),
        image_used=1,
    )
    db.add(pred)
    await db.flush()

    return CardiacPredictResponse(**result)


# =========================
# SIMPLE HISTORY (for chart)
# =========================
@router.get("/history")
async def cardiac_history():
    return [
        {"date": "Apr 10", "risk_score": 60},
        {"date": "Apr 17", "risk_score": 72},
        {"date": "Apr 24", "risk_score": 55},
        {"date": "May 01", "risk_score": 58},
    ]