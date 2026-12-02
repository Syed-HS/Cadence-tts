# Cadence TTS Studio

A lightweight, cloud-ready Text-to-Speech (TTS) web application powered by **Kokoro ONNX (`kokoro-v1.0.int8.onnx`)**, **FastAPI**, and a custom HTML frontend. Built for natural voice synthesis with persona selection, speed adjustment, and exact pause insertion.

## Features

- **Neural Speech Synthesis:** Runs `kokoro-v1.0.int8.onnx` via `onnxruntime` (`tts_engine.py`) for low-latency, CPU-friendly speech generation.
- **Voice Persona Selection:** Switch between curated Kokoro voice presets.
- **Granular Audio Controls:** Adjust speaking speed and insert precise pauses between phrases.
- **Custom Web Interface:** Served via FastAPI (`server.py`) with a clean frontend (`frontend/index.html`) for instant playback and WAV download.

## Project Structure

- `server.py` — FastAPI backend server and API routes
- `tts_engine.py` — Kokoro ONNX inference and audio processing
- `frontend/index.html` — Web UI
- `Dockerfile.render` / `render.yaml` — Render Docker deployment configuration
- `requirements.txt` — Python dependencies

## Deployment (Render)

Configured for continuous deployment on **Render** using `render.yaml` and `Dockerfile.render`, automatically fetching the Kokoro ONNX model weights at build time and binding Uvicorn to `0.0.0.0:$PORT`.

## Local Setup & Running

1. **Create a Virtual Environment (Python 3.10–3.13):**
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate