"""Database ORM models."""
import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    wound_predictions = relationship("WoundPrediction", back_populates="user", cascade="all, delete-orphan")
    cardiac_predictions = relationship("CardiacPrediction", back_populates="user", cascade="all, delete-orphan")


class WoundPrediction(Base):
    __tablename__ = "wound_predictions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    polymer_type = Column(String(50), nullable=False)
    polymer_ratio = Column(Float, nullable=False)
    plasticizer_content = Column(Float, nullable=False)
    film_thickness = Column(Float, nullable=False)
    mechanical_strength = Column(Float, nullable=False)
    swelling_ratio = Column(Float, nullable=False)
    degradation_rate = Column(Float, nullable=False)
    is_optimized = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="wound_predictions")


class CardiacPrediction(Base):
    __tablename__ = "cardiac_predictions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    collagen_volume_fraction = Column(Float)
    tgf_beta = Column(Float)
    mmp2_level = Column(Float)
    timp1_level = Column(Float)
    arsenic_exposure_years = Column(Float)
    ejection_fraction = Column(Float)
    lv_mass_index = Column(Float)
    e_a_ratio = Column(Float)
    risk_level = Column(String(20), nullable=False)
    confidence_score = Column(Float, nullable=False)
    feature_importances = Column(Text)
    image_used = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="cardiac_predictions")
