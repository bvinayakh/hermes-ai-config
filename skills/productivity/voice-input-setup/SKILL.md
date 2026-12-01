---
name: voice-input-setup
description: "Set up voice input for Hermes — local or remote whisper."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [voice, stt, whisper, transcription, audio]
    related_skills: [hermes-agent]
---

# Voice Input Setup

Set up voice input (STT) for Hermes Agent. Choose local or remote based on available hardware.

## When to Use Remote (DGX/Server) vs Local

| Factor | Local | Remote (DGX/Server) |
|--------|-------|---------------------|
| GPU available | Yes → local faster-whisper | No GPU → remote is faster |
| RAM < 8 GB | Local STT model (~300MB) fits but may be slow | Offload to server |
| Network latency < 10ms | Local is fine | No advantage |
| Already have whisper server | N/A | Use existing |

## Remote Whisper Server Setup

**Prerequisites:** SSH access to remote server with GPU.

1. **Install dependencies on remote server:**
   ```bash
   pip install faster-whisper fastapi uvicorn
   ```

2. **Create whisper server script:**
   ```python
   from fastapi import FastAPI, UploadFile, File
   from fastapi.responses import JSONResponse
   from faster_whisper import WhisperModel
   import tempfile, os

   app = FastAPI()
   model = WhisperModel("base", device="cuda", compute_type="float16")

   @app.post("/v1/audio/transcriptions")
   async def transcribe(file: UploadFile = File(...)):
       with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
           tmp.write(await file.read())
           tmp_path = tmp.name
       try:
           segments, info = model.transcribe(tmp_path, language="en")
           text = " ".join(s.text for s in segments)
       finally:
           os.unlink(tmp_path)
       return JSONResponse({"text": text})

   if __name__ == "__main__":
       import uvicorn
       uvicorn.run(app, host="0.0.0.0", port=8081)
   ```

3. **Run the server:**
   ```bash
   python whisper_server.py
   ```

4. **Update listen.sh on the mini PC** to send audio to the remote server:
   ```bash
   WHISPER_SERVER="http://<remote-ip>:<port>/v1/audio/transcriptions"
   arecord -D plughw:<mic-card>,0 -f S16_LE -r 16000 -c 1 -d $DURATION /tmp/voice_input.wav
   curl -s -F "file=@/tmp/voice_input.wav" "$WHISPER_SERVER"
   ```

## Local Whisper Setup

1. **Install faster-whisper:**
   ```bash
   python -c "import pm; pm.sync_venv(['stt-whisper'], explicit=True)"
   ```

2. **Configure in config.yaml:**
   ```yaml
   stt:
     enabled: true
     provider: local
     local:
       model: base
   ```

3. **Restart gateway:** `/restart` or exit and relaunch.

## Architecture: sherpa vs whisper

- **Sherpa** (wake word): Lightweight on-device keyword detector. Only recognizes the configured phrase (e.g., "jarvis"). Runs in the Hermes gateway, holds exclusive mic access, and releases it when the phrase is detected. Does NOT transcribe speech.
- **Whisper** (STT): Full speech-to-text model. Transcribes whatever is spoken. Runs on DGX (remote) or locally as fallback.
- **Flow:** sherpa detects "jarvis" → releases mic → voice pipeline records command → whisper transcribes → LLM responds → TTS speaks → sherpa resumes.
- **listen.sh is manual only:** It is NOT part of the Hermes voice pipeline. Use it for testing or when you don't want wake word. The built-in pipeline (say "jarvis" + command) handles everything automatically.

## Monitor wake word activity

A real-time status display is available at `scripts/wake-status.py`. Run it in a tmux pane:

```bash
tmux new-session -d -s wake-status 'python3 /home/hermes/.hermes/bin/wake-status.py'
```

Shows: listening state, wake word detection, recording, and transcription phases.

## Pitfalls

- **sudo on remote servers:** Many servers require sudo for docker. If `sudo` is blocked via SSH, set up passwordless sudo or run commands manually.
- **Port conflicts:** Ensure the whisper server port doesn't conflict with existing services (e.g., spark at 8080).
- **Audio format:** whisper expects WAV format. Convert if using other formats.
- **Network latency:** High latency to remote server adds delay to transcription.
- **Mic device detection:** Use `arecord -l` to find the correct mic device. Plantronics C320-M is `plughw:0,0` (card 0). Built-in laptop mics are typically `plughw:2,0` (ALC269VC Analog). Always verify with `arecord -l` — the card number changes if USB devices are plugged/unplugged.
- **Mic held by gateway:** The Hermes gateway uses the mic for wake word detection (sherpa). `arecord` will fail with "Device or resource busy" while the gateway is running. Disable wake word (`hermes config set wake_word.enabled false`) before recording, or use a second mic.
- **DGX whisper server port:** On the DGX Spark, the whisper server runs on port **8770**, not 8081. The endpoint is `/transcribe` (base64 audio), not `/v1/audio/transcriptions` (multipart file upload).
- **Whisper server persistence:** Background Python processes (`&`) die when the SSH session closes. Run the server in a tmux session (`tmux new-session -d -s whisper 'python3 stt_server.py'`) or as a systemd service so it survives reboots and disconnections.
- **listen.sh vs built-in pipeline:** The built-in voice pipeline (sherpa wake word → whisper STT) is the primary path. `listen.sh` is a manual override — disable wake word first, then run it.
