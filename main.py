"""Aplicacion local: recibe un archivo y guarda solamente sus predicciones."""

from datetime import datetime
from io import StringIO
import json

import pandas as pd
import pytz
from fastapi import FastAPI, File, HTTPException, UploadFile, status
from joblib import load
from sqlalchemy import text

import models
from database import SessionLocal, engine


models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="API local de prediccion")

try:
    model = load("linear_regression.joblib")
except Exception as exc:
    print(f"Error cargando el modelo: {exc}")
    model = None


def get_features(dataframe: pd.DataFrame) -> pd.DataFrame:
    normalized = dataframe.rename(columns={"stFlrSF": "1stFlrSF", "ndFlrSF": "2ndFlrSF"})
    expected = getattr(model, "feature_names_in_", None)
    if expected is None:
        return normalized
    missing = [column for column in expected if column not in normalized.columns]
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Faltan columnas requeridas por el modelo: {', '.join(missing)}",
        )
    return normalized[expected]


@app.get("/")
def root():
    return {"status": "ok", "message": "API local de prediccion"}


@app.get("/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "success", "message": "Connected to the database successfully."}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database connection failed: {exc}",
        ) from exc


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """Predict a CSV or JSON file and persist only its output rows locally."""
    if model is None:
        raise HTTPException(status_code=500, detail="El modelo no esta cargado.")

    file_name = file.filename or "input_file"
    if not file_name.lower().endswith((".csv", ".json")):
        raise HTTPException(status_code=400, detail="El archivo debe ser CSV o JSON.")

    try:
        content = (await file.read()).decode("utf-8")
        if file_name.lower().endswith(".csv"):
            dataframe = pd.read_csv(StringIO(content))
        else:
            payload = json.loads(content)
            dataframe = pd.DataFrame(payload if isinstance(payload, list) else [payload])

        predictions = model.predict(get_features(dataframe)).tolist()
        now = datetime.now(pytz.timezone("America/Lima"))
        session = SessionLocal()
        try:
            session.add_all(
                [
                    models.LocalPredictionOutput(
                        source_file=file_name,
                        row_number=index + 1,
                        prediction_result=prediction,
                        created_at=now,
                    )
                    for index, prediction in enumerate(predictions)
                ]
            )
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

        return {"file_name": file_name, "predictions": predictions}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
