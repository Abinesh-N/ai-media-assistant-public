from __future__ import annotations

import math
import shutil
import subprocess
import textwrap
import uuid
import wave
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .config import MEDIA_DIR


def _safe_name(prefix: str, ext: str) -> Path:
    return MEDIA_DIR / f"{prefix}-{uuid.uuid4().hex[:12]}.{ext}"


def _font(size: int = 34):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for item in candidates:
        try:
            return ImageFont.truetype(item, size=size)
        except Exception:
            pass
    return ImageFont.load_default()


def text_to_image(prompt: str) -> dict:
    """Generate a local poster image from text.

    This is the default fallback. Real provider integrations can replace this
    function while keeping the same response shape.
    """
    prompt = prompt.strip() or "AI-generated image"
    path = _safe_name("image", "png")
    width, height = 1024, 1024
    img = Image.new("RGB", (width, height), "#111827")
    draw = ImageDraw.Draw(img)

    # Gradient background
    for y in range(height):
        r = int(20 + 45 * y / height)
        g = int(24 + 70 * (1 - y / height))
        b = int(60 + 120 * math.sin(y / height * math.pi) ** 2)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    title_font = _font(56)
    body_font = _font(34)
    small_font = _font(24)
    draw.rounded_rectangle((70, 90, width - 70, height - 90), radius=42, outline="#93c5fd", width=4)
    draw.text((100, 135), "AI Media Assistant", font=small_font, fill="#bfdbfe")
    wrapped = textwrap.wrap(prompt, width=28)[:9]
    y = 250
    for line in wrapped:
        draw.text((105, y), line, font=title_font if y == 250 else body_font, fill="#f8fafc")
        y += 72
    draw.text((105, height - 170), "Text → Image demo output", font=small_font, fill="#d1d5db")
    img.save(path)
    return {"type": "image", "filename": path.name, "url": f"/media/{path.name}", "provider": "local-demo"}


def text_to_video(prompt: str) -> dict:
    """Generate a short animated MP4 from text using imageio/ffmpeg if available."""
    prompt = prompt.strip() or "AI-generated video"
    path = _safe_name("video", "mp4")
    width, height = 768, 432
    font = _font(32)
    small_font = _font(20)
    frames = []
    lines = textwrap.wrap(prompt, width=34)[:5]
    for i in range(36):
        phase = i / 35
        img = Image.new("RGB", (width, height), "#030712")
        draw = ImageDraw.Draw(img)
        for y in range(height):
            r = int(15 + 75 * phase)
            g = int(35 + 80 * y / height)
            b = int(95 + 80 * (1 - phase))
            draw.line([(0, y), (width, y)], fill=(r, g, b))
        radius = int(38 + 16 * math.sin(phase * math.pi * 2))
        cx = int(110 + phase * (width - 220))
        draw.ellipse((cx - radius, 65 - radius, cx + radius, 65 + radius), fill="#fbbf24")
        draw.rounded_rectangle((52, 118, width - 52, height - 52), radius=28, fill=(17, 24, 39), outline="#60a5fa", width=3)
        draw.text((78, 146), "Text → Video", font=small_font, fill="#bfdbfe")
        yy = 190
        for line in lines:
            draw.text((78, yy), line, font=font, fill="#f9fafb")
            yy += 43
        frames.append(np.asarray(img))
    try:
        imageio.mimsave(path, frames, fps=12)
        ext = "mp4"
    except Exception:
        path = path.with_suffix(".gif")
        imageio.mimsave(path, frames, fps=12)
        ext = "gif"
    return {"type": "video", "filename": path.name, "url": f"/media/{path.name}", "provider": "local-demo", "format": ext}


def text_to_voice(text: str) -> dict:
    text = text.strip() or "Hello from AI Media Assistant"
    if shutil.which("say"):
        path = _safe_name("voice", "aiff")
        subprocess.run(["say", "-o", str(path), text], check=True, timeout=30)
        return {"type": "audio", "filename": path.name, "url": f"/media/{path.name}", "provider": "macos-say"}

    # Portable fallback: simple tone WAV so endpoint still returns audio.
    path = _safe_name("voice", "wav")
    sample_rate = 22050
    duration = 1.25
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    tone = (0.25 * np.sin(2 * np.pi * 440 * t) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(tone.tobytes())
    return {"type": "audio", "filename": path.name, "url": f"/media/{path.name}", "provider": "tone-fallback", "note": "Install a TTS provider for spoken output."}


def voice_to_text(audio_path: Path) -> dict:
    """Transcribe audio with faster-whisper if installed; otherwise guidance."""
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except Exception:
        return {
            "text": "",
            "provider": "not-configured",
            "message": "Install faster-whisper (`pip install faster-whisper`) or connect an STT provider to enable transcription.",
        }
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _info = model.transcribe(str(audio_path))
    text = " ".join(segment.text.strip() for segment in segments).strip()
    return {"text": text, "provider": "faster-whisper"}
