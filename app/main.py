from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.database import init_db
from app.utils.logging_config import configure_logging

configure_logging()

app = FastAPI(
    title="HL7 Intelligence Pipeline",
    description="Synthetic HL7 v2 ingestion, validation, analytics, and anomaly detection API.",
    version="1.0.0",
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.on_event("startup")
def startup() -> None:
    init_db()


app.include_router(router)


@app.get("/", include_in_schema=False)
def landing_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/charts/plotly.min.js", include_in_schema=False)
def plotly_bundle() -> FileResponse:
    from importlib.resources import files

    bundle = files("plotly").joinpath("package_data", "plotly.min.js")
    return FileResponse(
        str(bundle), media_type="application/javascript", headers={"Cache-Control": "public, max-age=86400"}
    )
