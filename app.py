import os
import urllib.request
import gradio as gr
from server import app as cadence_api

MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx"
VOICES_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"

if not os.path.exists("kokoro-v1.0.onnx"):
    print("Downloading kokoro-v1.0.onnx...")
    urllib.request.urlretrieve(MODEL_URL, "kokoro-v1.0.onnx")

if not os.path.exists("voices-v1.0.bin"):
    print("Downloading voices-v1.0.bin...")
    urllib.request.urlretrieve(VOICES_URL, "voices-v1.0.bin")

with gr.Blocks() as dummy_blocks:
    gr.Markdown("Cadence TTS Studio")

app = gr.mount_gradio_app(cadence_api, dummy_blocks, path="/gradio")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)