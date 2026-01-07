"""
AI Video & Image Editor - Main Application
Windows-compatible version
"""
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Video & Image Editor API",
    description="Professional AI-powered media processing API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directories
UPLOAD_DIR = Path("uploads")
PROCESSED_DIR = Path("processed")

for directory in [UPLOAD_DIR, PROCESSED_DIR]:
    directory.mkdir(exist_ok=True)

# Import routes
try:
    from app.routes import processing, health
    app.include_router(processing.router)
    app.include_router(health.router)
    logger.info("Routes loaded successfully")
except ImportError as e:
    logger.error(f"Error loading routes: {e}")

# Mount static files
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.mount("/processed", StaticFiles(directory=PROCESSED_DIR), name="processed")

# Startup event
@app.on_event("startup")
async def startup_event():
    logger.info("AI Editor API starting up...")
    logger.info(f"Upload directory: {UPLOAD_DIR.absolute()}")
    logger.info(f"Processed directory: {PROCESSED_DIR.absolute()}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("AI Editor API shutting down...")

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "AI Video & Image Editor API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/api/docs",
            "health": "/api/health",
            "upload": "/api/v1/upload/{type}",
            "process": "/api/v1/process/{type}"
        }
    }

# Simple Windows compatibility check
@app.get("/api/compatibility")
async def compatibility_check():
    return {
        "os": sys.platform,
        "python_version": sys.version,
        "windows_compatible": True,
        "notes": "Running on Windows. Some features may require FFmpeg installation."
    }