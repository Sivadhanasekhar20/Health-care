"""Pydantic schemas for wound dressing module."""
from pydantic import BaseModel, Field
from typing import Optional, List


class WoundPredictRequest(BaseModel):
    polymer_type: str = Field(..., description="Alginate, Chitosan, or Cellulose")
    polymer_ratio: float = Field(..., ge=0.1, le=1.0, description="Polymer ratio (0.1-1.0)")
    plasticizer_content: float = Field(..., ge=0.0, le=50.0, description="Plasticizer content (%)")
    film_thickness: float = Field(..., ge=0.01, le=5.0, description="Film thickness (mm)")


class WoundPredictResponse(BaseModel):
    mechanical_strength: float
    swelling_ratio: float
    degradation_rate: float
    recommendation: str
    polymer_type: str
    polymer_ratio: float
    plasticizer_content: float
    film_thickness: float


class WoundOptimizeRequest(BaseModel):
    polymer_type: Optional[str] = Field(None, description="Fix polymer type, or None for all")
    target: str = Field("balanced", description="Optimization target: strength, swelling, degradation, balanced")


class WoundOptimizeResponse(BaseModel):
    best_formulation: WoundPredictResponse
    all_results: List[WoundPredictResponse]


class WoundHistoryItem(BaseModel):
    id: int
    polymer_type: str
    polymer_ratio: float
    plasticizer_content: float
    film_thickness: float
    mechanical_strength: float
    swelling_ratio: float
    degradation_rate: float
    is_optimized: bool
    created_at: str
