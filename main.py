import os
from contextlib import asynccontextmanager
from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from models import User, Organization, OrganizationMember, Project, ProjectMember, Property, PropertyLocation, Building, BuildingFloor, Measurement, Calculation, RateAnalysis, Inspection, Observation, Document, ValuationRecord, ValuationItem, CostRecord, Sale, Report, ReportTemplate  # noqa: F401

from routes.health import router as health_router
from routes.auth import router as auth_router
from routes.organizations import router as organizations_router
from routes.projects import router as projects_router
from routes.properties import router as properties_router
from routes.measurements import router as measurements_router
from routes.calculations import router as calculations_router
from routes.rate_analysis import router as rate_analysis_router
from routes.inspections import router as inspections_router
from routes.documents import router as documents_router
from routes.valuations import router as valuations_router
from routes.reports import router as reports_router
from routes.structural_design import router as structural_design_router


def initialize_database():
    """Bring the configured database to the latest reviewed Alembic revision."""
    config = Config(str(Path(__file__).resolve().parent / "alembic.ini"))
    command.upgrade(config, "head")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Civil Evaluator Backend",
    description="Backend API for Nepal's Civil Property Evaluation System",
    version="1.0.0",
    lifespan=lifespan,
)

# Serve the production Vite build from the same origin as the API.
FRONTEND_DIST = Path(__file__).resolve().parent / "frontend" / "dist"
if FRONTEND_DIST.is_dir():
    @app.get("/", include_in_schema=False)
    def frontend_home():
        return FileResponse(FRONTEND_DIST / "index.html")

app.include_router(
    structural_design_router,
    prefix="/api/v1",
    tags=["Structural Design"],
)

app.include_router(
    rate_analysis_router,
    prefix="/api/v1",
    tags=["Rate Analysis"]
)

app.include_router(
    calculations_router,
    prefix="/api/v1",
    tags=["Standalone Calculations"]
)

app.include_router(
    reports_router,
    prefix="/api/v1",
    tags=["Reports"]
)

app.include_router(
    valuations_router,
    prefix="/api/v1",
    tags=["Valuation & Finance"]
)

app.include_router(
    documents_router,
    prefix="/api/v1",
    tags=["Documents"]
)

app.include_router(
    inspections_router,
    prefix="/api/v1",
    tags=["Inspections"]
)

app.include_router(
    measurements_router,
    prefix="/api/v1",
    tags=["Measurements"]
)

app.include_router(
    properties_router,
    prefix="/api/v1",
    tags=["Properties & Buildings"]
)

app.include_router(
    projects_router,
    prefix="/api/v1",
    tags=["Projects"]
)

frontend_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGIN",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5180,http://127.0.0.1:5180,http://localhost:5181,http://127.0.0.1:5181",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(
    organizations_router,
    prefix="/api/v1/organizations",
    tags=["Organizations"]
)

app.include_router(health_router)

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

if FRONTEND_DIST.is_dir():
    # Mount last so API routes, health checks and /docs take priority.
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")