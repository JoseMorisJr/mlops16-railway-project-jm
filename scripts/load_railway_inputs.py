"""Insert a CSV or JSON file into the Railway prediction_inputs table."""

import argparse
import json
import os
import sys
from datetime import datetime
from io import StringIO
from pathlib import Path

import pandas as pd
import pytz

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

database_url = os.getenv("DATABASE_URL")
if not database_url:
    raise SystemExit(
        "DATABASE_URL no esta definida. Ejecuta este script en la consola de Railway "
        "o usa `railway run python scripts/load_railway_inputs.py data/xtest.csv`."
    )
if not database_url.startswith(("postgres://", "postgresql://")):
    raise SystemExit("DATABASE_URL debe apuntar a PostgreSQL para cargar los inputs de Railway.")

import railway_models
from database import SessionLocal, engine


railway_models.Base.metadata.create_all(bind=engine)


def read_file(path: Path) -> pd.DataFrame:
    content = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".csv":
        frame = pd.read_csv(StringIO(content))
    elif path.suffix.lower() == ".json":
        payload = json.loads(content)
        frame = pd.DataFrame(payload if isinstance(payload, list) else [payload])
    else:
        raise ValueError("El archivo debe ser CSV o JSON.")

    normalized = frame.rename(columns={"1stFlrSF": "stFlrSF", "2ndFlrSF": "ndFlrSF"})
    missing = [field for field in railway_models.RAILWAY_INPUT_FIELDS if field not in normalized.columns]
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {', '.join(missing)}")
    return normalized[list(railway_models.RAILWAY_INPUT_FIELDS)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Carga inputs a PostgreSQL para Railway.")
    parser.add_argument("file", nargs="?", default="data/sample_batch.json")
    args = parser.parse_args()
    source = Path(args.file)
    if not source.is_file():
        raise SystemExit(f"No existe el archivo: {source}")

    dataframe = read_file(source)
    now = datetime.now(pytz.timezone("America/Lima"))
    session = SessionLocal()
    try:
        rows = [
            railway_models.RailwayPredictionInput(
                **record, file_name=source.name, created_at=now
            )
            for record in dataframe.to_dict(orient="records")
        ]
        session.add_all(rows)
        session.commit()
        print(json.dumps({"inserted": len(rows), "input_ids": [row.id for row in rows]}))
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
