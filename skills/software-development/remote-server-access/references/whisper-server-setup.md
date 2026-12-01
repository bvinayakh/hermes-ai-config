# Remote Whisper Server Setup

Set up a whisper transcription server on a remote machine (e.g., DGX) for STT.

## Quick Setup on Remote Server

### 1. Install dependencies

```bash
pip install faster-whisper fastapi uvicorn pydantic
```

### 2. Create the server script

This server uses base64-encoded audio (no multipart upload), which is more reliable over SSH:

```python
import uvicorn
import base64
import tempfile
import os
from faster_whisper import WhisperModel
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="STT Service")

MODEL_PATH = "/home/sree/.cache/huggingface/hub/models--Systran--faster-whisper-large-v3/snapshots/edaa852ec7e145841d8ffdb056a99866b5f0a478"

_model = None

def load_model():
    global _model
    if _model is None:
        _model = WhisperModel(MODEL_PATH, device="cuda", compute_type="float16",
                              device_index=0, num_workers=4)
    return _model

class TranscribeRequest(BaseModel):
    audio_base64: str
    language: str = "en"

@app.get("/health")
def health():
    return {"status": "ok", "model": "large-v3", "device": "cuda"}

@app.post("/transcribe")
def transcribe(req: TranscribeRequest):
    model = load_model()
    audio_data = base64.b64decode(req.audio_base64)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio_data)
        audio_path = f.name
    try:
        segments, info = model.transcribe(audio_path, language=req.language,
                                          beam_size=5, vad_filter=True,
                                          vad_parameters=dict(min_silence_duration_ms=500))
        return {"text": "".join(seg.text for seg in segments).strip(),
                "language": info.language,
                "language_probability": info.language_probability}
    finally:
        os.unlink(audio_path)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8770, workers=1)
```

### 3. Run the server

```bash
python stt_server.py
```

### 4. Verify it works

```bash
curl -s http://<server-ip>:8770/health
```

## Configure listen.sh on the Client

Update `~/.hermes/bin/listen.sh` to use the correct endpoint and device:

```bash
WHISPER_SERVER="http://<server-ip>:8770/transcribe"
arecord -D plughw:0,0 -f S16_LE -r 16000 -c 1 -d "$DURATION" "$RECORD_FILE"
audio_b64=$(base64 -w 0 "$RECORD_FILE")
curl -s -X POST "$WHISPER_SERVER" \
    -H "Content-Type: application/json" \
    -d "{\"audio_base64\": \"$audio_b64\", \"language\": \"en\"}"
```

## Pitfalls

- **Port conflicts** — ensure the whisper server port (8770) doesn't conflict with existing services.
- **Mic busy** — the Hermes gateway holds the mic for wake word detection. Stop wake word before recording.
- **Audio format** — whisper expects WAV format. The `listen.sh` recorder produces 16kHz 16-bit mono WAV, which is the correct format.
- **Network latency** — high latency to the remote server adds delay to transcription. For <10ms latency on a local network, remote is fine.
- **HTTPS** — this setup uses HTTP. For remote/untrusted networks, add a reverse proxy with TLS.
