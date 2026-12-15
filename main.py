from fastapi import FastAPI

from database.connection import Base, engine
from models.user import User

from routes.health import router as health_router
from routes.auth import router as auth_router


# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Civil Evaluator Backend",
    description="Backend API for Nepal's Civil Property Evaluation System",
    version="1.0.0"
)

app.include_router(health_router)

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)