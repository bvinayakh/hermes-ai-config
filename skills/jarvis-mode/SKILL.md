---
name: jarvis-mode
description: "Use when user wants Jarvis mode — always speak responses."
version: 2.0.0
author: Hermes Agent
---

# Jarvis Mode

## When to use
User has enabled "Jarvis mode" — always speak responses aloud AND display text on screen.

## How to respond
1. Generate your text response normally
2. Run: `/home/hermes/.hermes/bin/speak.sh "your response text"`
3. The script generates TTS via edge-tts and plays it in the background via ffmpeg pipe + aplay
4. Return the text response immediately (don't wait for audio)

## Voice input: Wake Word System (recommended)
- **wake_jarvis.py** (`/home/hermes/.hermes/bin/wake_jarvis.py`): Background process that continuously monitors the Plantronics C320-M mic for the "Jarvis" wake word using openwakeword.
  - Must be run with the venv Python interpreter: `/home/hermes/.hermes/installs/019d0d114d22b7e6/environments/0dbf5e85f9d845849558e54007e405ea/venv/bin/python3 /home/hermes/.hermes/bin/wake_jarvis.py`
  - The shebang line (`#!/.../venv/bin/python3`) ensures correct Python version — **never run with system `python3`** (3.13) because numpy C-extensions are built for 3.14 and will fail with `ImportError: No module named 'numpy._core._multiarray_umath'`
  - Uses openwakeword library with the "hey_jarvis" ONNX model (downloaded to `/tmp/hey_jarvis.onnx`)
  - When "Jarvis" is detected, records 5 seconds of audio and transcribes via SpeechRecognition
  - Saves transcribed command to `/tmp/jarvis_command.txt`
  - **Pitfall**: openwakeword `Model` constructor uses `wakeword_model_paths=[...]` (with 's'), NOT `wakeword_models`
  - **Pitfall**: set `vad_threshold=0.0` to disable voice-activity gating (the Silero VAD can suppress detections on low-volume audio)

- **jarvis_poller.sh** (`/home/hermes/.hermes/bin/jarvis_poller.sh`): Background process that polls `/tmp/jarvis_command.txt` for new commands.
  - Compares current content against `/tmp/jarvis_last_command.txt`
  - When a new command is detected, outputs it to stdout and clears the file
  - **Pitfall**: the script must NOT call `pkill -f jarvis_poller.sh` at startup — it kills itself on launch

- **Starting both**: Run wake_jarvis.py first (takes ~2s to load model), then start jarvis_poller.sh. Both should run as background processes.

## Voice input: Direct listen.sh (fallback)
- Script: `/home/hermes/.hermes/bin/listen.sh [duration]` (default 5 seconds)
- Records from Plantronics C320-M mic (plughw:2,0) at 16kHz mono
- Uses SpeechRecognition library with Google Web Speech API for transcription
- The Plantronics C320-M has a noise-canceling boom mic — user must speak within 1-2 cm of the mic tip
- Audio levels are very low (~-70 dB mean) — the mic picks up almost nothing unless spoken to directly
- If transcription fails repeatedly, check: mic is physically close to mouth, USB firmly seated, no mute switch active
- If the venv is missing SpeechRecognition, install with: `pip3 install --target <venv>/lib/python3.14/site-packages SpeechRecognition`

## Notes
- edge-tts is fast and local (no API calls)
- Audio plays in background via ffmpeg pipe to aplay hw:1,0 (3.5mm jack)
- User can say "stop speaking" or "disable Jarvis mode" to turn it off
- Save user preference in memory: "User wants Jarvis mode: always speak responses aloud AND display text on screen."
- Voice: en-GB-ThomasNeural, rate -15%, pitch -30Hz (deep Batman-style)
- speak.sh script: /home/hermes/.hermes/bin/speak.sh
- Always use speak.sh — never use the text_to_speech tool for responses
- **Pitfall**: custom ffmpeg build does NOT support ALSA output directly — always pipe through `aplay` (e.g., `ffmpeg ... | aplay hw:1,0`), never `ffmpeg -y -i input.mp3 -f alsa hw:1,0`
