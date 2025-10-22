"""
FastAPI application entry point.
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import time
from app.core.config import settings
from app.core.logging import logger, log_api_call
from app.api import projects, executives, posts, sample_posts, generation, onboarding
from app.services.auto_generation_scheduler import get_scheduler

# Create FastAPI app
app = FastAPI(
    title="Flywheel MVP - AI Content Generation Platform",
    description="Multi-agent AI system for generating authentic LinkedIn content",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests with timing."""
    start_time = time.time()

    # Process request
    response = await call_next(request)

    # Calculate duration
    duration_ms = (time.time() - start_time) * 1000

    # Log request
    log_api_call(
        endpoint=request.url.path,
        method=request.method,
        status_code=response.status_code,
        duration_ms=duration_ms
    )

    return response


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors."""
    logger.warning(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation error",
            "code": "VALIDATION_ERROR",
            "detail": exc.errors()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle uncaught exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "code": "INTERNAL_ERROR",
            "detail": "An unexpected error occurred"
        }
    )


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "version": "1.0.0"
    }


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Flywheel MVP API",
        "version": "1.0.0",
        "description": "AI-powered LinkedIn content generation platform",
        "docs": "/docs",
        "health": "/health"
    }


# Include routers
app.include_router(projects.router, prefix=settings.API_V1_PREFIX)
app.include_router(executives.router, prefix=settings.API_V1_PREFIX)
app.include_router(posts.router, prefix=settings.API_V1_PREFIX)
app.include_router(sample_posts.router, prefix=settings.API_V1_PREFIX)
app.include_router(generation.router, prefix=settings.API_V1_PREFIX)
app.include_router(onboarding.router, prefix=settings.API_V1_PREFIX)


# Startup event
@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    logger.info(
        f"Starting Flywheel MVP API in {settings.ENVIRONMENT} mode (NO AUTH)",
        extra={"version": "1.0.0"}
    )

    # Start auto-generation scheduler
    scheduler = get_scheduler()
    scheduler.start(run_time="02:00")  # Run daily at 2 AM
    logger.info("[Startup] Auto-generation scheduler started (runs daily at 2 AM)")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    logger.info("Shutting down Flywheel MVP API")

    # Stop auto-generation scheduler
    scheduler = get_scheduler()
    scheduler.stop()
    logger.info("[Shutdown] Auto-generation scheduler stopped")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.ENVIRONMENT == "development" else False,
        log_level=settings.LOG_LEVEL.lower()
    )
