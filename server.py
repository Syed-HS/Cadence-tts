import traceback
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from tts_engine import synthesize_speech

app = FastAPI(title="Cadence TTS Studio v2")

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"


class SpeakRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=25000)
    persona: str = Field(default="executive_closer")
    speed: float | None = Field(default=None, ge=0.7, le=1.4)


@app.post("/api/speak")
def generate_audio(payload: SpeakRequest):
    try:
        wav_bytes, text_hash = synthesize_speech(
            text=payload.text,
            persona_key=payload.persona,
            speed_override=payload.speed,
        )
        return Response(
            content=wav_bytes,
            media_type="audio/wav",
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                "Pragma": "no-cache",
                "X-Text-Hash": text_hash,
            },
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"{type(exc).__name__}: {exc}")


@app.get("/")
def serve_ui():
    return FileResponse(
        FRONTEND_DIR / "index.html",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
    )
