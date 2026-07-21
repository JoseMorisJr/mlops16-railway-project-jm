# API de Prediccion de Precios de Viviendas

Proyecto de MLOps Bootcamp. Incluye dos flujos de trabajo:

- **Local:** recibe un archivo CSV o JSON, genera predicciones y guarda solo los resultados en SQLite.
- **Railway:** lee datos previamente cargados en una tabla PostgreSQL (`prediction_inputs`) y guarda los resultados en otra tabla (`prediction_outputs`).

## Requisitos

- Python 3.11 o superior.
- Dependencias del archivo `requirements.txt`.

El modelo fue serializado con `scikit-learn 1.8.0`; por esa razon la version se encuentra fijada en las dependencias.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 1. Ejecucion local

Inicia la aplicacion local:

```powershell
uvicorn main:app --reload
```

La API quedara disponible en `http://127.0.0.1:8000`.

### Endpoints locales

| Metodo | Endpoint | Descripcion |
| --- | --- | --- |
| `GET` | `/` | Confirma que la API esta disponible. |
| `GET` | `/health` | Verifica la conexion con SQLite. |
| `POST` | `/predict` | Recibe un archivo CSV o JSON y genera predicciones. |

La respuesta contiene las predicciones generadas. En local, el archivo es la fuente de entrada y no se persiste en la base de datos. Solo se almacenan los resultados en la tabla SQLite:

```text
local_prediction_outputs
```

La base local se crea como `test.db` en la raiz del proyecto.

## 2. Despliegue en Railway

Railway utiliza la aplicacion `main_railway.py`, configurada en `railway.toml`.

1. Sube el proyecto a un repositorio GitHub.
2. Crea un proyecto nuevo en Railway desde el repositorio.
3. Agrega un servicio PostgreSQL.
4. En las variables del servicio de la API, asigna `DATABASE_URL` con la URL del servicio PostgreSQL.
5. Genera un dominio publico en **Settings > Networking**.

Al iniciar, Railway crea estas tablas en PostgreSQL:

```text
prediction_inputs
prediction_outputs
```

### Cargar inputs en PostgreSQL

Abre la consola del servicio de Railway y ejecuta el siguiente comando:

```bash
python scripts/load_railway_inputs.py data/sample_batch.json
```

El script acepta archivos JSON o CSV. Por ejemplo:

```bash
python scripts/load_railway_inputs.py data/xtest.csv
```

Este paso inserta los registros en `prediction_inputs`; todavia no genera predicciones.

Si tienes instalada la CLI de Railway y vinculaste el proyecto, puedes ejecutar el mismo cargador desde tu computadora. Railway inyecta la variable remota automaticamente:

```powershell
railway run python scripts/load_railway_inputs.py data/xtest.csv
```

### Generar outputs desde la tabla input

Realiza una solicitud sin body al endpoint desplegado:

```text
POST https://TU-DOMINIO.up.railway.app/predict
```

La API lee los registros pendientes de `prediction_inputs`, ejecuta el modelo y guarda cada resultado en `prediction_outputs` mediante la relacion `input_id`.

Los endpoints disponibles en Railway son:

| Metodo | Endpoint | Descripcion |
| --- | --- | --- |
| `GET` | `/` | Confirma que la API desplegada esta disponible. |
| `GET` | `/health` | Verifica la conexion con PostgreSQL. |
| `POST` | `/predict` | Procesa los registros pendientes de `prediction_inputs`. |

## 3. Evidencias para la entrega

Toma capturas de:

1. El despliegue exitoso en Railway.
2. La respuesta de `GET /health`.
3. La ejecución de `POST /predict`.
4. Los registros de las tablas input y output.

Puedes usar estas consultas SQL en PostgreSQL:

```sql
SELECT * FROM prediction_inputs ORDER BY id;
SELECT * FROM prediction_outputs ORDER BY id;

SELECT
    i.id,
    i.file_name,
    o.prediction_result,
    o.created_at
FROM prediction_inputs AS i
JOIN prediction_outputs AS o ON o.input_id = i.id
ORDER BY i.id;
```
