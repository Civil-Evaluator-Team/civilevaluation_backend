
from fastapi import FastAPI
from routes.health import router as health_router

app = FastAPI(
    title="Civil Evaluator Backend",
    description="Backend API for Nepal's Civil Property Evaluation System",
    version="1.0.0"
)

app.include_router(health_router)
