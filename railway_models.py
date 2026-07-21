"""Tablas de PostgreSQL para el flujo desplegado en Railway."""

import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base

RAILWAY_INPUT_FIELDS = (
    "MSSubClass", "MSZoning", "LotArea", "LotShape", "LandContour", "LotConfig",
    "Neighborhood", "OverallQual", "OverallCond", "YearRemodAdd", "RoofStyle",
    "Exterior1st", "ExterQual", "Foundation", "BsmtQual", "BsmtExposure",
    "BsmtFinType1", "HeatingQC", "CentralAir", "stFlrSF", "ndFlrSF", "GrLivArea",
    "BsmtFullBath", "FullBath", "HalfBath", "KitchenQual", "TotRmsAbvGrd",
    "Functional", "Fireplaces", "FireplaceQu", "GarageFinish", "GarageCars",
    "PavedDrive", "WoodDeckSF", "ScreenPorch", "SaleCondition",
)


class RailwayPredictionInput(Base):
    __tablename__ = "prediction_inputs"

    id = Column(Integer, primary_key=True, index=True)
    MSSubClass = Column(Float, nullable=False)
    MSZoning = Column(Float, nullable=False)
    LotArea = Column(Float, nullable=False)
    LotShape = Column(Float, nullable=False)
    LandContour = Column(Float, nullable=False)
    LotConfig = Column(Float, nullable=False)
    Neighborhood = Column(Float, nullable=False)
    OverallQual = Column(Float, nullable=False)
    OverallCond = Column(Float, nullable=False)
    YearRemodAdd = Column(Float, nullable=False)
    RoofStyle = Column(Float, nullable=False)
    Exterior1st = Column(Float, nullable=False)
    ExterQual = Column(Float, nullable=False)
    Foundation = Column(Float, nullable=False)
    BsmtQual = Column(Float, nullable=False)
    BsmtExposure = Column(Float, nullable=False)
    BsmtFinType1 = Column(Float, nullable=False)
    HeatingQC = Column(Float, nullable=False)
    CentralAir = Column(Float, nullable=False)
    stFlrSF = Column(Float, nullable=False)
    ndFlrSF = Column(Float, nullable=False)
    GrLivArea = Column(Float, nullable=False)
    BsmtFullBath = Column(Float, nullable=False)
    FullBath = Column(Float, nullable=False)
    HalfBath = Column(Float, nullable=False)
    KitchenQual = Column(Float, nullable=False)
    TotRmsAbvGrd = Column(Float, nullable=False)
    Functional = Column(Float, nullable=False)
    Fireplaces = Column(Float, nullable=False)
    FireplaceQu = Column(Float, nullable=False)
    GarageFinish = Column(Float, nullable=False)
    GarageCars = Column(Float, nullable=False)
    PavedDrive = Column(Float, nullable=False)
    WoodDeckSF = Column(Float, nullable=False)
    ScreenPorch = Column(Float, nullable=False)
    SaleCondition = Column(Float, nullable=False)
    file_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow, nullable=False)

    output = relationship("RailwayPredictionOutput", back_populates="input", uselist=False)


class RailwayPredictionOutput(Base):
    __tablename__ = "prediction_outputs"

    id = Column(Integer, primary_key=True, index=True)
    input_id = Column(Integer, ForeignKey("prediction_inputs.id"), nullable=False, unique=True)
    prediction_result = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow, nullable=False)

    input = relationship("RailwayPredictionInput", back_populates="output")
