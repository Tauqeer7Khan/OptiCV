from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import logger
from app.api.routes import upload, ml_endpoints, feedback, auth, subscriptions

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        openapi_url=f"{settings.API_V1_STR}/openapi.json"
    )

    # Setup CORS for Next.js frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(upload.router, prefix=settings.API_V1_STR)
    app.include_router(ml_endpoints.router, prefix=f"{settings.API_V1_STR}/ml")
    app.include_router(feedback.router, prefix=f"{settings.API_V1_STR}/feedback")
    app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication"])
    app.include_router(subscriptions.router, prefix=f"{settings.API_V1_STR}/billing", tags=["Billing"])

    @app.on_event("startup")
    async def startup_event():
        logger.info(f"Starting up {settings.PROJECT_NAME} version {settings.VERSION}")

    @app.get("/health")
    def health_check():
        return {"status": "ok", "service": settings.PROJECT_NAME}

    return app

app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
