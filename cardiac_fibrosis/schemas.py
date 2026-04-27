"""Pydantic schemas for cardiac fibrosis module."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, List


class CardiacPredictRequest(BaseModel):
    collagen_volume_fraction: float = Field(..., ge=0, le=100, description="Collagen Volume Fraction (%)")
    tgf_beta: float = Field(..., ge=0, le=500, description="TGF-β level (pg/mL)")
    mmp2_level: float = Field(..., ge=0, le=1000, description="MMP-2 level (ng/mL)")
    timp1_level: float = Field(..., ge=0, le=1000, description="TIMP-1 level (ng/mL)")
    arsenic_exposure_years: float = Field(..., ge=0, le=50, description="Years of arsenic exposure")
    ejection_fraction: float = Field(..., ge=10, le=80, description="Ejection Fraction (%)")
    lv_mass_index: float = Field(..., ge=30, le=250, description="LV Mass Index (g/m²)")
    e_a_ratio: float = Field(..., ge=0.3, le=3.0, description="E/A Ratio")


class CardiacPredictResponse(BaseModel):
    risk_level: str
    confidence_score: float
    feature_importances: Dict[str, float]
    explanation: str
    input_summary: Dict[str, float]


class CardiacHistoryItem(BaseModel):
    id: int
    risk_level: str
    confidence_score: float
    collagen_volume_fraction: Optional[float]
    tgf_beta: Optional[float]
    arsenic_exposure_years: Optional[float]
    ejection_fraction: Optional[float]
    image_used: bool
    created_at: str
