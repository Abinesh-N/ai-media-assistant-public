from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from .config import MEDIA_DIR
from .services import text_to_image, text_to_video, text_to_voice, voice_to_text

app = FastAPI(title="AI Media Assistant", version="0.1.0")
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")


@app.get("/health")
def health() -> dict:
    return {"ok": True, "media_dir": str(MEDIA_DIR)}


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>AI Media Assistant</title>
  <style>
    body { margin: 0; font-family: Inter, system-ui, Arial, sans-serif; background: #0f172a; color: #e5e7eb; }
    main { max-width: 1100px; margin: 0 auto; padding: 32px 18px; }
    h1 { font-size: 42px; margin-bottom: 8px; }
    p { color: #cbd5e1; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; }
    .card { background: #111827; border: 1px solid #334155; border-radius: 18px; padding: 18px; box-shadow: 0 10px 30px #0004; }
    textarea, input[type=file] { width: 100%; box-sizing: border-box; border-radius: 12px; border: 1px solid #475569; background: #020617; color: #f8fafc; padding: 12px; }
    button { margin-top: 10px; border: 0; border-radius: 999px; padding: 10px 16px; background: #3b82f6; color: white; font-weight: 700; cursor: pointer; }
    button:hover { background: #2563eb; }
    .result { margin-top: 12px; min-height: 28px; color: #bfdbfe; word-break: break-word; }
    img, video, audio { width: 100%; margin-top: 10px; border-radius: 12px; }
    code { background: #020617; padding: 2px 6px; border-radius: 6px; }
  </style>
</head>
<body>
<main>
  <h1>AI Media Assistant</h1>
  <p>One platform for Text→Image, Text→Video, Text→Voice, and Voice→Text.</p>
  <div class="grid">
    <section class="card"><h2>Text to Image</h2><textarea id="imgPrompt" rows="5">A futuristic city at sunrise</textarea><button onclick="sendText('/api/text-to-image','imgPrompt','imgResult')">Generate Image</button><div id="imgResult" class="result"></div></section>
    <section class="card"><h2>Text to Video</h2><textarea id="vidPrompt" rows="5">A rocket launching into a colorful galaxy</textarea><button onclick="sendText('/api/text-to-video','vidPrompt','vidResult')">Generate Video</button><div id="vidResult" class="result"></div></section>
    <section class="card"><h2>Text to Voice</h2><textarea id="voiceText" rows="5">Welcome to the AI Media Assistant.</textarea><button onclick="sendText('/api/text-to-voice','voiceText','voiceResult')">Generate Voice</button><div id="voiceResult" class="result"></div></section>
    <section class="card"><h2>Voice to Text</h2><input id="audioFile" type="file" accept="audio/*" /><button onclick="uploadAudio()">Transcribe</button><div id="sttResult" class="result"></div></section>
  </div>
</main>
<script>
async function sendText(endpoint, inputId, resultId) {
  const result = document.getElementById(resultId);
  result.textContent = 'Working...';
  const form = new FormData();
  form.append(endpoint.includes('voice') ? 'text' : 'prompt', document.getElementById(inputId).value);
  const res = await fetch(endpoint, { method: 'POST', body: form });
  const data = await res.json();
  renderMedia(result, data);
}
function renderMedia(result, data) {
  result.innerHTML = `<code>${data.provider || 'provider'}</code>`;
  if (data.type === 'image') result.innerHTML += `<img src="${data.url}" />`;
  if (data.type === 'video') result.innerHTML += `<video src="${data.url}" controls autoplay loop></video>`;
  if (data.type === 'audio') result.innerHTML += `<audio src="${data.url}" controls></audio>`;
  if (data.message) result.innerHTML += `<p>${data.message}</p>`;
}
async function uploadAudio() {
  const file = document.getElementById('audioFile').files[0];
  const result = document.getElementById('sttResult');
  if (!file) { result.textContent = 'Choose an audio file first.'; return; }
  result.textContent = 'Transcribing...';
  const form = new FormData();
  form.append('file', file);
  const res = await fetch('/api/voice-to-text', { method: 'POST', body: form });
  const data = await res.json();
  result.innerHTML = `<code>${data.provider}</code><p>${data.text || data.message}</p>`;
}
</script>
</body>
</html>
"""


@app.post("/api/text-to-image")
def api_text_to_image(prompt: str = Form(...)) -> dict:
    return text_to_image(prompt)


@app.post("/api/text-to-video")
def api_text_to_video(prompt: str = Form(...)) -> dict:
    return text_to_video(prompt)


@app.post("/api/text-to-voice")
def api_text_to_voice(text: str = Form(...)) -> dict:
    return text_to_voice(text)


@app.post("/api/voice-to-text")
async def api_voice_to_text(file: UploadFile = File(...)) -> dict:
    suffix = Path(file.filename or "audio.wav").suffix or ".wav"
    target = MEDIA_DIR / f"upload-{Path(file.filename or 'audio').stem}-{suffix}"
    content = await file.read()
    target.write_bytes(content)
    return voice_to_text(target)
