"""
File processing routes - Windows compatible version
"""
import os
import uuid
import shutil
from pathlib import Path
from typing import Optional, Dict, Any
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["processing"])

# Directories
BASE_DIR = Path(__file__).parent.parent.parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
PROCESSED_DIR = BASE_DIR / "processed"

# Ensure directories exist
UPLOAD_DIR.mkdir(exist_ok=True)
PROCESSED_DIR.mkdir(exist_ok=True)

# In-memory task store (for demo, use Redis in production)
tasks_store = {}

# Supported formats
SUPPORTED_IMAGE_FORMATS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}
SUPPORTED_VIDEO_FORMATS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".wmv"}

def get_file_type(filename: str) -> str:
    """Determine if file is image or video based on extension"""
    ext = Path(filename).suffix.lower()
    if ext in SUPPORTED_IMAGE_FORMATS:
        return "image"
    elif ext in SUPPORTED_VIDEO_FORMATS:
        return "video"
    else:
        return "unknown"

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    file_type: Optional[str] = Form(None)
):
    """
    Upload a file for processing
    """
    try:
        # Read file content
        contents = await file.read()
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        original_ext = Path(file.filename).suffix.lower()
        filename = f"{file_id}{original_ext}"
        
        # Determine file type
        detected_type = get_file_type(file.filename)
        if file_type and file_type != detected_type:
            logger.warning(f"File type mismatch: declared={file_type}, detected={detected_type}")
        
        # Save file
        file_path = UPLOAD_DIR / filename
        with open(file_path, "wb") as f:
            f.write(contents)
        
        # Get file info
        file_size = os.path.getsize(file_path)
        
        # Create task entry
        task_id = str(uuid.uuid4())
        tasks_store[task_id] = {
            "id": task_id,
            "file_id": file_id,
            "filename": filename,
            "original_name": file.filename,
            "file_type": detected_type,
            "file_size": file_size,
            "status": "uploaded",
            "uploaded_at": os.path.getctime(file_path),
            "operations": []
        }
        
        return {
            "success": True,
            "task_id": task_id,
            "file_id": file_id,
            "filename": filename,
            "file_type": detected_type,
            "size_bytes": file_size,
            "download_url": f"/api/v1/download/{filename}",
            "process_url": f"/api/v1/process/{task_id}"
        }
        
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/files")
async def list_files():
    """List all uploaded files"""
    files = []
    for file_path in UPLOAD_DIR.glob("*"):
        if file_path.is_file():
            files.append({
                "name": file_path.name,
                "size": file_path.stat().st_size,
                "modified": file_path.stat().st_mtime,
                "type": get_file_type(file_path.name)
            })
    
    return {"files": files, "count": len(files)}

@router.post("/process/{task_id}")
async def process_file(
    task_id: str,
    operation: str = Form(...),
    parameters: Optional[str] = Form("{}")
):
    """
    Process a file with specified operation
    """
    if task_id not in tasks_store:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks_store[task_id]
    
    # Parse parameters
    import json
    try:
        params = json.loads(parameters)
    except:
        params = {}
    
    # Update task status
    task["status"] = "processing"
    task["operations"].append({
        "operation": operation,
        "parameters": params,
        "started_at": os.path.getctime(__file__)  # Placeholder
    })
    
    # For Windows demo, we'll simulate processing
    # In production, this would call Celery task
    
    # Simulate processing delay
    import time
    time.sleep(2)  # Simulate processing
    
    # Generate a mock result
    result_filename = f"processed_{task['filename']}"
    result_path = PROCESSED_DIR / result_filename
    
    # For demo, copy the file (in real app, process it)
    source_path = UPLOAD_DIR / task['filename']
    if source_path.exists():
        shutil.copy2(source_path, result_path)
    
    # Update task
    task["status"] = "completed"
    task["result_url"] = f"/api/v1/download/processed/{result_filename}"
    task["completed_at"] = time.time()
    
    return {
        "success": True,
        "task_id": task_id,
        "status": "completed",
        "result_url": task["result_url"],
        "message": f"File processed with {operation}"
    }

@router.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """Get status of a processing task"""
    if task_id not in tasks_store:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return tasks_store[task_id]

@router.get("/download/{filename}")
async def download_file(filename: str):
    """Download a file"""
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        # Check in processed
        file_path = PROCESSED_DIR / filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/octet-stream"
    )

@router.get("/download/processed/{filename}")
async def download_processed(filename: str):
    """Download a processed file"""
    file_path = PROCESSED_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/octet-stream"
    )

@router.delete("/file/{filename}")
async def delete_file(filename: str):
    """Delete a file"""
    # Check in uploads
    upload_path = UPLOAD_DIR / filename
    processed_path = PROCESSED_DIR / filename
    
    deleted = []
    
    if upload_path.exists():
        upload_path.unlink()
        deleted.append(f"uploads/{filename}")
    
    if processed_path.exists():
        processed_path.unlink()
        deleted.append(f"processed/{filename}")
    
    if not deleted:
        raise HTTPException(status_code=404, detail="File not found")
    
    return {
        "success": True,
        "deleted": deleted,
        "message": f"Deleted {len(deleted)} file(s)"
    }