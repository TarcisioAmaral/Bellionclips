from fastapi import FastAPI, HTTPException, BackgroundTasks, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from contextlib import asynccontextmanager
import logging
import os
from pathlib import Path
from dotenv import load_dotenv

from routes import clips
from orchestrator import JobManager, JobOrchestrator
from models import CreateJobRequest, Job

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    logger.info("=" * 80)
    logger.info("BellionClips API Server Starting...")
    logger.info("=" * 80)
    logger.info(f"Temp directory: ./temp")
    logger.info(f"Output directory: ./output")
    logger.info(f"WhisperX API: {os.getenv('WHISPERX_API_URL', 'Not configured')}")
    
    # Initialize database connection
    try:
        from database import init_db, close_db
        logger.info("Initializing database connection...")
        await init_db()
        logger.info("Database connection established successfully")
    except Exception as e:
        logger.warning(f"Database initialization failed: {e}")
        logger.warning("Running in fallback mode (in-memory storage)")
    
    logger.info("=" * 80)
    
    yield
    
    # Shutdown
    logger.info("BellionClips API Server Shutting down...")
    try:
        from database import close_db
        await close_db()
        logger.info("Database connection closed")
    except Exception as e:
        logger.warning(f"Error closing database: {e}")

# Create FastAPI app
app = FastAPI(
    title="BellionClips API",
    description="Unified API for viral clip generation with captions",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default port
        "http://localhost:3000",  # Vite configured port
        "http://localhost:3001",  # Vite fallback port (when 3000 is busy)
        "http://localhost:3008",  # Alternative frontend port
        "http://localhost:3003",  # Alternative frontend port
        "http://localhost:8001",  # Backend port (for swagger UI)
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3003",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

# Initialize JobManager and Orchestrator
job_manager = JobManager()
job_orchestrator = JobOrchestrator(job_manager)

# Include routers
app.include_router(clips.router)

from routes import youtube
app.include_router(youtube.router)

# Authentication routes (Story 6.2)
from auth.oauth import router as auth_router
app.include_router(auth_router)

# Payment routes (Story 6.3)
from payments.stripe_service import router as payments_router
app.include_router(payments_router)

# Credits routes (Story 6.4)
from payments.credits_routes import router as credits_router
app.include_router(credits_router)


# Create necessary directories
os.makedirs("./temp", exist_ok=True)
os.makedirs("./output", exist_ok=True)
os.makedirs("../videos_output/final", exist_ok=True)

# Video output directory
VIDEOS_OUTPUT_DIR = Path("../videos_output/final")

@app.get("/api/download/{filename}")
async def download_video(filename: str):
    """
    Download a processed video file.
    """
    from fastapi.responses import FileResponse
    
    file_path = VIDEOS_OUTPUT_DIR / filename
    
    if not file_path.exists():
        # Try searching for files that contain the filename
        matching_files = list(VIDEOS_OUTPUT_DIR.glob(f"*{filename}*"))
        if matching_files:
            file_path = matching_files[0]
        else:
            raise HTTPException(status_code=404, detail=f"Video file not found: {filename}")
    
    return FileResponse(
        path=str(file_path),
        media_type="video/mp4",
        filename=filename
    )

@app.get("/api/stream/{filename}")
async def stream_video(filename: str, request: Request):
    """
    Stream a processed video file with universal browser support.
    Handles both full file requests (200 OK) and range requests (206 Partial Content).
    Works with Opera GX, Chrome, Safari, Firefox, Edge, and all modern browsers.
    """
    from fastapi.responses import StreamingResponse
    
    file_path = VIDEOS_OUTPUT_DIR / filename
    
    if not file_path.exists():
        matching_files = list(VIDEOS_OUTPUT_DIR.glob(f"*{filename}*"))
        if matching_files:
            file_path = matching_files[0]
        else:
            raise HTTPException(status_code=404, detail=f"Video file not found: {filename}")
            
    file_size = file_path.stat().st_size
    range_header = request.headers.get("range")

    # Universal browser support: handle both Range and non-Range requests
    start = 0
    end = file_size - 1
    status_code = 200  # Default to full content
    
    if range_header:
        # Parse Range header for partial content (seeking support)
        status_code = 206  # Partial content
        try:
            range_str = range_header.replace("bytes=", "")
            range_parts = range_str.split("-")
            
            if range_parts[0]:
                start = int(range_parts[0])
                
            if len(range_parts) > 1 and range_parts[1]:
                end = int(range_parts[1])
                
        except ValueError:
            # Fallback to full content if parsing fails
            status_code = 200
            start = 0
            end = file_size - 1
    
    # Ensure end is valid
    if end >= file_size:
        end = file_size - 1
        
    chunk_size = end - start + 1
    
    def iterfile():
        with open(file_path, mode="rb") as f:
            f.seek(start)
            # Stream in chunks to support all browsers and avoid memory issues
            bytes_to_read = chunk_size
            chunk_read_size = 65536  # 64KB chunks for optimal streaming
            while bytes_to_read > 0:
                read_size = min(chunk_read_size, bytes_to_read)
                chunk = f.read(read_size)
                if not chunk:
                    break
                yield chunk
                bytes_to_read -= len(chunk)
    
    # Build headers for universal browser compatibility
    headers = {
        "Accept-Ranges": "bytes",
        "Content-Length": str(chunk_size),
        "Content-Type": "video/mp4",
        "Cache-Control": "public, max-age=3600",  # Enable caching for better performance
    }
    
    # Only add Content-Range for partial content (206)
    if status_code == 206:
        headers["Content-Range"] = f"bytes {start}-{end}/{file_size}"
    
    return StreamingResponse(
        iterfile(),
        status_code=status_code,
        headers=headers,
        media_type="video/mp4"
    )


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "BellionClips API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "generate_clips": "POST /api/clips/generate",
            "get_video": "GET /api/clips/video/{filename}",
            "create_job": "POST /api/jobs",
            "get_job": "GET /api/jobs/{id}",
            "health": "GET /api/health"
        }
    }

@app.post("/api/jobs", response_model=Job)
async def create_job(
    request: CreateJobRequest, 
    background_tasks: BackgroundTasks,
    http_request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Creates a new job for the given YouTube URL with optional configuration.
    
    For authenticated users with 0 credits, returns 402 Payment Required.
    Anonymous users can still create jobs (backward compatibility).
    """
    logger.info(f"Creating job for URL: {request.url}")
    logger.info(f"Config: duration {request.clip_duration_min}-{request.clip_duration_max}s, style={request.caption_style}, ratio={request.aspect_ratio}")
    
    # Check credits for authenticated users (Story 6.4 - AC3)
    user_id = None
    access_token = http_request.cookies.get("access_token")
    if access_token:
        from auth.jwt import verify_access_token
        from repositories.payment_repository import PaymentRepository
        
        payload = verify_access_token(access_token)
        if payload:
            user_id = payload.get("sub")
            
            # Check if user has any credits
            payment_repo = PaymentRepository(db)
            balance = await payment_repo.get_credit_balance(user_id)
            
            if balance <= 0:
                logger.warning(f"User {user_id} attempted job creation with 0 credits")
                raise HTTPException(
                    status_code=402,
                    detail={
                        "message": "Insufficient credits",
                        "credits_balance": balance,
                        "upgrade_url": "/pricing",
                        "required_action": "Please upgrade your plan to continue processing videos."
                    }
                )
            
            logger.info(f"User {user_id} has {balance} credits available")
    
    job = job_manager.create_job(
        youtube_url=request.url,
        clip_duration_min=request.clip_duration_min,
        clip_duration_max=request.clip_duration_max,
        caption_style=request.caption_style,
        aspect_ratio=request.aspect_ratio
    )
    
    # Store user_id for credit deduction on completion
    if user_id:
        # Note: This would need to be persisted in a real implementation
        # For now, we log it - orchestrator will handle deduction
        logger.info(f"Job {job.id} linked to user {user_id}")
    
    # Trigger background processing
    background_tasks.add_task(job_orchestrator.process_job, job.id)
    
    return job

@app.get("/api/jobs/{job_id}", response_model=Job)
async def get_job(job_id: str):
    """
    Retrieves a job by its ID.
    """
    job = job_manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    # Pass app object directly (not string) to avoid reimport issues
    uvicorn.run(
        app,  # Direct object reference, no reimport needed
        host=host,
        port=port,
        log_level="info"
    )
