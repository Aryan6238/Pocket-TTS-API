import io
import logging
import soundfile as sf
import numpy as np
import torch

from .config import settings

# Configure logging
logger = logging.getLogger(__name__)

# Attempt import
try:
    from pocket_tts import TTSModel
except ImportError:
    logger.warning("pocket-tts package not found. Ensure it is installed via pip.")
    TTSModel = None

import threading
# ... (existing imports)

class TTSHandler:
    """
    Singleton handler for the Pocket-TTS (TTSModel).
    """
    _instance = None
    _model = None
    _voice_states = {} # Cache for voice states
    _lock = threading.Lock() # Ensure thread safety

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._lock: # Double-checked locking
                if cls._instance is None:
                    cls._instance = super(TTSHandler, cls).__new__(cls)
        return cls._instance


    def __init__(self):
        if self._model is None:
            self._load_model()

    def _load_model(self):
        """Loads the Pocket-TTS model."""
        if TTSModel is None:
            raise ImportError("pocket-tts library is missing.")
        
        target_device = settings.device
        if target_device == "auto":
            target_device = "cuda" if torch.cuda.is_available() else "cpu"
            
        logger.info(f"Loading Pocket-TTS model (target: {target_device})...")
        try:
            # Initialize model using factory method
            self._model = TTSModel.load_model()
            
            # GPU Support
            if target_device == "cuda" and torch.cuda.is_available():
                if hasattr(self._model, 'to'):
                     self._model.to('cuda')
                logger.info("Model moved to GPU (CUDA).")
            else:
                 logger.info("Model running on CPU.")
            
            # Pre-load default voice (alba)
            logger.info("Pre-loading default voice state ('alba')...")
            self._voice_states['default'] = self._model.get_state_for_audio_prompt('alba')
            self._voice_states['alba'] = self._voice_states['default']
            
            logger.info("Pocket-TTS model loaded successfully.")
        except Exception as e:
            logger.critical(f"Failed to load Pocket-TTS model: {e}")
            raise RuntimeError(f"Model load failed: {e}")

    def generate_audio(self, text: str, voice: str = "default", speed: float = 1.0) -> bytes:
        """
        Generates audio from text using the loaded model.
        Returns: WAV audio bytes.
        """
        # Validation
        if not text or not text.strip():
            raise ValueError("Input text cannot be empty.")
        if len(text) > settings.input_max_length:
            raise ValueError(f"Text length exceeds {settings.input_max_length} characters.")

        with self._lock: # Thread-safe execution
            if not self._model:
                raise RuntimeError("Model is not loaded.")

            try:
                # Get or load voice state
                if voice not in self._voice_states:
                    logger.info(f"Loading voice state for: {voice}")
                    try:
                        self._voice_states[voice] = self._model.get_state_for_audio_prompt(voice)
                    except Exception as e:
                        logger.warning(f"Failed to load voice '{voice}', falling back to default: {e}")
                        voice = "default"
                
                voice_state = self._voice_states.get(voice, self._voice_states['default'])
                
                logger.info(f"Generating audio for text (len: {len(text)}) with voice: {voice}")
                
                # Correct API method: generate_audio(voice_state, text)
                output = self._model.generate_audio(voice_state, text)
            
                # Processing output
                # Typically returns a torch.Tensor or numpy array
                sample_rate = 24000 # Default for Pocket-TTS
                audio_data = output

                if isinstance(output, tuple) and len(output) >= 2:
                    audio_data, sample_rate = output[0], output[1]
                    
                # Convert to numpy if tensor
                if not isinstance(audio_data, np.ndarray):
                    if isinstance(audio_data, torch.Tensor):
                        audio_data = audio_data.cpu().numpy()
                    else:
                        audio_data = np.array(audio_data)

                # Ensure 1D array for mono
                if len(audio_data.shape) > 1:
                    audio_data = audio_data.flatten()

                # Write to WAV buffer
                buffer = io.BytesIO()
                sf.write(buffer, audio_data, sample_rate, format='WAV')
                buffer.seek(0)
                return buffer.read()

            except Exception as e:
                logger.error(f"Error during audio generation: {e}")
                import traceback
                logger.error(traceback.format_exc())
                raise RuntimeError(f"Audio generation failed: {e}")
