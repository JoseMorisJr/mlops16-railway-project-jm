"""Aplicacion desplegable: predice solamente desde la tabla input de PostgreSQL."""

from datetime import datetime

import pandas as pd
import pytz
from fastapi import Depends, FastAPI, HTTPException, status
from joblib import load
from sqlalchemy import text
from sqlalchemy.orm import Session

import railway_models
from database import engine, get_db


railway_models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="API Railway de prediccion JM")

try:
    model = load("linear_regression.joblib")
except Exception as exc:
    print(f"Error cargando el modelo: {exc}")
    model = None


@app.get("/")
def root():
    return {"status": "ok", "message": "API Railway de prediccion desde PostgreSQL"}


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "success", "message": "Connected to the database successfully."}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database connection failed: {exc}",
        ) from exc


@app.post("/predict")
def predict(db: Session = Depends(get_db)):
    """Read pending rows from prediction_inputs and save them to prediction_outputs."""
    if model is None:
        raise HTTPException(status_code=500, detail="El modelo no esta cargado.")

    pending_inputs = (
        db.query(railway_models.RailwayPredictionInput)
        .outerjoin(railway_models.RailwayPredictionOutput)
        .filter(railway_models.RailwayPredictionOutput.id.is_(None))
        .order_by(railway_models.RailwayPredictionInput.id)
        .all()
    )
    if not pending_inputs:
        return {"processed": 0, "message": "No hay inputs pendientes de prediccion.", "predictions": []}

    dataframe = pd.DataFrame(
        [
            {field: getattr(item, field) for field in railway_models.RAILWAY_INPUT_FIELDS}
            for item in pending_inputs
        ]
    ).rename(columns={"stFlrSF": "1stFlrSF", "ndFlrSF": "2ndFlrSF"})
    expected = getattr(model, "feature_names_in_", None)
    if expected is not None:
        dataframe = dataframe[expected]

    values = model.predict(dataframe).tolist()
    now = datetime.now(pytz.timezone("America/Lima"))
    try:
        outputs = [
            railway_models.RailwayPredictionOutput(
                input_id=input_row.id,
                prediction_result=value,
                created_at=now,
            )
            for input_row, value in zip(pending_inputs, values)
        ]
        db.add_all(outputs)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "processed": len(outputs),
        "predictions": [
            {"input_id": output.input_id, "prediction": output.prediction_result}
            for output in outputs
        ],
    }
