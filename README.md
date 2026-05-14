# AI Media Assistant

A small single-platform AI assistant web app with four core tools:

- **Text to Image**
- **Text to Video**
- **Text to Voice**
- **Voice to Text**

The project is intentionally provider-pluggable. It works locally with safe demo/fallback generators, and can be connected to real AI providers with environment variables.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000

## Provider configuration

Create `.env` from `.env.example` and add keys when available:

- `OPENAI_API_KEY` — optional, for future OpenAI image/audio integrations.
- `FAL_KEY` — optional, for hosted image/video providers.
- `REPLICATE_API_TOKEN` — optional, for hosted media generation providers.

Without provider keys, the app still runs using local demo modes:

- Text to image: creates a styled local poster image from the prompt.
- Text to video: creates a short animated video/GIF-like MP4 from the prompt.
- Text to voice: uses macOS `say` when available, otherwise creates a placeholder WAV tone.
- Voice to text: uses `faster-whisper` if installed; otherwise returns setup guidance.

## API endpoints

- `GET /` — single web UI
- `POST /api/text-to-image`
- `POST /api/text-to-video`
- `POST /api/text-to-voice`
- `POST /api/voice-to-text`
- `GET /media/{filename}` — generated media files
- `GET /health`

## Repository automation

This repo is configured to be pushed automatically every day at **12:00 AM Central Time** by a Hermes cron job on the host machine.
