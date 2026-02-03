import sys
import os

# Add the current directory to path so we can import app
sys.path.append(os.getcwd())

from app.tts import TTSHandler

def test_tts_generation():
    print("Initializing TTS Handler...")
    try:
        handler = TTSHandler()
        
        text = "Welcome to the Pocket TTS API test."
        print(f"Generating audio for: '{text}'")
        
        audio_bytes = handler.generate_audio(text, speed=1.0)
        
        assert len(audio_bytes) > 0, "Generated audio bytes should not be empty"
        assert audio_bytes[:4] == b'RIFF', "Output should be a valid WAV file (RIFF header)"
        
        output_file = "output.wav"
        with open(output_file, "wb") as f:
            f.write(audio_bytes)
            
        print(f"Success! Audio saved to {output_file}")
        
    except ImportError as e:
        print(f"Skipping test due to missing dependencies: {e}")
    except Exception as e:
        print(f"Test failed with error: {e}")
        raise

if __name__ == "__main__":
    test_tts_generation()
