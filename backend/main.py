from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.router import api_router
from backend.core.exceptions import register_exception_handlers
from backend.models.response import APIResponse

app = FastAPI(
    title="FinAgent AI API",
    description="Backend API for the FinAgent AI Financial Automation Platform",
    version="0.1.0",
    responses={
        404: {
            "model": APIResponse[None],
            "description": "Resource not found",
        },
        422: {
            "model": APIResponse[None],
            "description": "Request validation failed",
        },
        500: {
            "model": APIResponse[None],
            "description": "Internal server error",
        },
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(api_router)


@app.get("/", tags=["System"])
def root():
    return {
        "message": "Welcome to FinAgent AI API",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "finagent-ai-backend",
        "version": "0.1.0",
    }
