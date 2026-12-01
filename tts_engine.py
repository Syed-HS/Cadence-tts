import io
from pydoc import text
import re
from pathlib import Path
import numpy as np
import gc
import hashlib
import soundfile as sf
from kokoro_onnx import Kokoro

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = str(BASE_DIR / "kokoro-v1.0.onnx")
VOICES_PATH = str(BASE_DIR / "voices-v1.0.bin")

kokoro = Kokoro(MODEL_PATH, VOICES_PATH)
SAMPLE_RATE = 24000


def _blend_voices(voice_a: str, voice_b: str, weight_a: float = 0.65):
    va = kokoro.get_voice_style(voice_a)
    vb = kokoro.get_voice_style(voice_b)
    return (va * weight_a) + (vb * (1.0 - weight_a))


PERSONA_PROFILES = {
    "executive_closer": {
        "voice": _blend_voices("am_michael", "am_fenrir", 0.65),
        "speed": 1.15,
        "block_pause": 0.18,
    },
    "warm_mentor": {
        "voice": _blend_voices("af_heart", "af_bella", 0.60),
        "speed": 1.05,
        "block_pause": 0.28,
    },
    "male_standard": {
        "voice": "am_adam",
        "speed": 1.08,
        "block_pause": 0.22,
    },
    "female_standard": {
        "voice": "af_bella",
        "speed": 1.08,
        "block_pause": 0.22,
    },
}


def _batch_chunks(text: str, max_chars: int = 450) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    batches: list[str] = []
    current = ""
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        if len(current) + len(s) + 1 <= max_chars:
            current = f"{current} {s}".strip()
        else:
            if current:
                batches.append(current)
            current = s
    if current:
        batches.append(current)
    return batches


def _trim_silence(audio: np.ndarray, threshold: float = 0.01) -> np.ndarray:
    non_silent = np.where(np.abs(audio) > threshold)[0]
    if len(non_silent) == 0:
        return audio
    start = max(0, int(non_silent[0]) - 600)
    end = min(len(audio), int(non_silent[-1]) + 600)
    return audio[start:end]


def synthesize_speech(
    text: str,
    persona_key: str = "executive_closer",
    speed_override: float | None = None,
) -> tuple[bytes, str]:
    clean_text = text.strip()
    text_hash = hashlib.sha256(clean_text.encode("utf-8")).hexdigest()[:12]
    print(
        f"[TTS-v2] Synthesizing hash={text_hash} | chars={len(clean_text)} | preview={clean_text[:35]!r}"
    )

    profile = PERSONA_PROFILES.get(persona_key, PERSONA_PROFILES["executive_closer"])
    voice = profile["voice"]
    speed = speed_override if speed_override is not None else profile["speed"]
    block_pause = profile["block_pause"]

    tokens = re.split(r"(\[PAUSE=\d+(?:\.\d+)?s\])", clean_text)
    audio_chunks: list[np.ndarray] = []

    for token in tokens:
        token = token.strip()
        if not token:
            continue

        pause_match = re.match(r"^\[PAUSE=(\d+(?:\.\d+)?)s\]$", token, re.IGNORECASE)
        if pause_match:
            seconds = float(pause_match.group(1))
            audio_chunks.append(np.zeros(int(SAMPLE_RATE * seconds), dtype=np.float32))
            continue

        for batch in _batch_chunks(token):
            samples, sr = kokoro.create(batch, voice=voice, speed=speed, lang="en-us")
            if samples is not None and len(samples) > 0:
                audio_chunks.append(_trim_silence(samples.astype(np.float32)))
                audio_chunks.append(np.zeros(int(sr * block_pause), dtype=np.float32))

    if not audio_chunks:
        raise ValueError("No valid speakable text provided.")

    final_audio = np.concatenate(audio_chunks)
    peak = float(np.max(np.abs(final_audio)))
    if peak < 1e-5:
        raise RuntimeError("TTS engine produced silent audio.")

    final_audio = (final_audio / peak) * 0.92

    buffer = io.BytesIO()
    sf.write(buffer, final_audio, SAMPLE_RATE, format="WAV")
    wav_bytes = buffer.getvalue()

    buffer.close()
    del audio_chunks, final_audio
    gc.collect()

    return wav_bytes, text_hash
