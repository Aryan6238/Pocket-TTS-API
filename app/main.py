from fastapi import FastAPI, HTTPException, status, Request
from fastapi.responses import Response, StreamingResponse
from contextlib import asynccontextmanager
import logging
import time
import io

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from .config import settings
from .schemas import TTSRequest, ErrorResponse
from .tts import TTSHandler

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=settings.log_level
)
logger = logging.getLogger("api")

# Rate Limiter
limiter = Limiter(key_func=get_remote_address)

# Global handler
tts_handler = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global tts_handler
    logger.info("Starting up Pocket-TTS API...")
    try:
        tts_handler = TTSHandler()
        logger.info("Model service initialized.")
    except Exception as e:
        logger.critical(f"Critical failure initializing model: {e}")
        tts_handler = None
    yield
    logger.info("Shutting down API...")

app = FastAPI(title="Pocket-TTS API", version="1.1.0", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log incoming requests and processing time."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s")
    return response

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.critical(f"Unhandled exception: {exc}")
    return Response(content='{"detail": "Internal Server Error"}', media_type="application/json", status_code=500)

@app.post("/tts", response_class=Response)
@limiter.limit(settings.rate_limit)
def generate_speech(request: Request, body: TTSRequest):
    """
    Generate speech. Supports streaming via ?stream=true query param (simulated).
    """
    global tts_handler
    if not tts_handler:
        raise HTTPException(status_code=503, detail="TTS Service Unavailable")

    try:
        # Check for stream query param. 
        # Note: Since body is JSON, mixing query params is standard in FastAPI.
        is_stream = request.query_params.get("stream", "false").lower() == "true"

        audio_bytes = tts_handler.generate_audio(
            body.text, body.voice, body.speed
        )
        
        if is_stream:
            # Simulate streaming by yielding chunks of the generated file
            # In a real scenario, we'd hook into the model's generator if available.
            def iterfile():
                chunk_size = 4096
                with io.BytesIO(audio_bytes) as f:
                    while chunk := f.read(chunk_size):
                        yield chunk
            
            return StreamingResponse(
                iterfile(),
                media_type="audio/wav",
                headers={"Content-Disposition": "attachment; filename=speech.wav"}
            )
        else:
            return Response(
                content=audio_bytes, 
                media_type="audio/wav",
                headers={"Content-Disposition": "attachment; filename=speech.wav"}
            )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Generation error: {e}")
        raise HTTPException(status_code=500, detail="Internal processing error")

@app.get("/health")
def health():
    status_code = 200 if tts_handler else 503
    return Response(
        content='{"status": "' + ('healthy' if tts_handler else 'unhealthy') + '"}', 
        media_type="application/json", 
        status_code=status_code
    )
