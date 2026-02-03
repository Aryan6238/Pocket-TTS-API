from pydantic import BaseModel, Field
from .config import settings

class TTSRequest(BaseModel):
    """
    Request model for the Text-to-Speech generation.
    """
    text: str = Field(
        ..., 
        min_length=1, 
        max_length=settings.input_max_length, 
        description="The text content to convert to speech.",
        example="Hello, welcome to Pocket TTS."
    )
    voice: str = Field(
        "default", 
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="The voice identifier to use for synthesis. Alphanumeric only."
    )
    speed: float = Field(
        1.0, 
        ge=0.1, 
        le=5.0, 
        description="Speech speed multiplier (must be between 0.1 and 5.0)."
    )

class ErrorResponse(BaseModel):
    """
    Standard error response model.
    """
    detail: str
