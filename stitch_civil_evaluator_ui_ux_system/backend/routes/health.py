
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def home():
    return {
        "message": "Welcome to Civil Evaluator Backend",
        "status": "success"
    }


@router.get("/health")
def health_check():
    return {
        "message": "Server is running",
        "status": "success"
    }


@router.get("/test")
def test_api():
    return {
        "message": "API is working successfully",
        "status": "success"
    }
