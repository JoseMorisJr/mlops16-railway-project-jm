"""Tablas usadas exclusivamente por la aplicacion local."""

import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String

from database import Base


class LocalPredictionOutput(Base):
    __tablename__ = "local_prediction_outputs"

    id = Column(Integer, primary_key=True, index=True)
    source_file = Column(String, nullable=False)
    row_number = Column(Integer, nullable=False)
    prediction_result = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow, nullable=False)
