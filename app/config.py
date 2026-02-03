import os
from pydantic import BaseModel

class Settings(BaseModel):
    """
    Application configuration.
    """
    # Service
    input_max_length: int = int(os.getenv("INPUT_MAX_LENGTH", 500))
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", 8000))
    
    # Model
    model_name: str = os.getenv("MODEL_NAME", "kyutai/pocket-tts")
    device: str = os.getenv("DEVICE", "auto") # auto, cpu, cuda
    
    # Rate Limiting
    rate_limit: str = os.getenv("RATE_LIMIT", "100/minute")

    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()
