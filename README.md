# Pocket-TTS API

A high-performance, production-ready REST API wrapper for the [Kyutai Pocket-TTS](https://huggingface.co/kyutai/pocket-tts) model. This service enables text-to-speech generation with a focus on ease of deployment and clean architecture.

## Overview

- **Framework**: FastAPI (Python 3.10)
- **Model**: Kyutai Pocket-TTS
- **Output**: WAV Audio
- **Deployment**: Dockerized, optimized non-root container

## Setup Instructions

### 1. Local Development

**Prerequisites:** Python 3.10+

1.  **Navigate to the project directory:**
    ```bash
    cd pocket_tts_api
    ```

2.  **Create and activate a virtual environment (Recommended):**
    ```bash
    # Windows
    python -m venv venv
    .\venv\Scripts\activate
    
    # Linux/Mac
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the application:**
    ```bash
    uvicorn app.main:app --host 0.0.0.0 --port 8000
    ```
    The API will be available at `http://localhost:8000`.

### 2. Docker Deployment

1.  **Build the image:**
    ```bash
    docker build -t pocket-tts-api .
    ```

2.  **Run the container:**
    ```bash
    docker run -p 8000:8000 pocket-tts-api
    ```
    The service runs on port 8000 by default.

## API Documentation

### **Generate Audio**
`POST /tts`

Converts input text into speech audio.

**Request Header:**
- `Content-Type: application/json`

**Request Body:**
```json
{
  "text": "Hello, welcome to Pocket TTS.",
  "voice": "default",
  "speed": 1.0
}
```

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `text` | string | Yes | The text to convert. Max 500 characters. |
| `voice` | string | No | Voice ID. Default: "default". |
| `speed` | float | No | Speed multiplier (0.1 - 5.0). Default: 1.0. |

**Response:**
- **Success (200 OK)**: Binary WAV file download.
- **Error (400 Bad Request)**: Invalid input (e.g., text too long).
- **Error (503 Service Unavailable)**: Model failed to load.

### Usage Examples

**cURL:**
```bash
curl -X POST "http://localhost:8000/tts" \
     -H "Content-Type: application/json" \
     -d "{\"text\": \"Hello world\", \"speed\": 1.0}" \
     --output output.wav
```

**Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/tts",
    json={"text": "Hello world", "voice": "default"}
)

if response.status_code == 200:
    with open("output.wav", "wb") as f:
        f.write(response.content)
    print("Audio saved to output.wav")
else:
    print(f"Error: {response.text}")
```

### Health Check
`GET /health`
Returns the status of the service and model availability.

## Assumptions & Limitations

- **Model Download**: The model is downloaded automatically on the first run (or during the Docker build). This requires an internet connection initially.
- **Concurrency**: The inference runs synchronously in a threaded worker. Extremely high concurrency on a single instance may lead to latency.
- **Audio Format**: Currently outputs WAV format only.
- **Hardware**: optimized for CPU inference; GPU usage requires installing `torch` with CUDA support manually.
