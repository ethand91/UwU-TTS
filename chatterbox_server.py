"""
Chatterbox Turbo remote inference server.
Run this on the Linux/GPU machine:

    pip install chatterbox-tts fastapi uvicorn python-multipart
    python chatterbox_server.py

Mac connects via CHATTERBOX_REMOTE_URL=http://<linux-ip>:5051
Voice refs are sent as base64 in the request — no file sync needed.
"""

import base64
import io
import logging
import threading

import torch
import torchaudio
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Chatterbox Turbo Server")

_model = None
_model_lock = threading.Lock()


def _get_device() -> str:
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def _load_model():
    global _model
    if _model is not None:
        return _model
    with _model_lock:
        if _model is not None:
            return _model
        from chatterbox.tts import ChatterboxTTS
        device = _get_device()
        logger.info(f"Loading Chatterbox Turbo on {device}…")
        _model = ChatterboxTTS.from_pretrained(device=device)
        logger.info("Chatterbox Turbo ready ✅")
    return _model


class TTSRequest(BaseModel):
    text: str
    audio_prompt_b64: str       # base64-encoded WAV reference clip
    exaggeration: float = 0.40
    cfg_weight: float = 0.50


@app.on_event("startup")
async def startup():
    # Pre-warm the model so first request isn't slow.
    _load_model()


@app.get("/health")
def health():
    device = _get_device()
    loaded = _model is not None
    return {"status": "ok", "device": device, "model_loaded": loaded}


@app.post("/tts")
def tts(req: TTSRequest):
    try:
        model = _load_model()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Model load failed: {e}")

    # Decode voice ref from caller — no file system dependency on this server.
    try:
        ref_bytes = base64.b64decode(req.audio_prompt_b64)
        ref_buf = io.BytesIO(ref_bytes)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Bad audio_prompt_b64: {e}")

    try:
        wav = model.generate(
            req.text,
            audio_prompt_path=ref_buf,
            exaggeration=req.exaggeration,
            cfg_weight=req.cfg_weight,
        )
        out_buf = io.BytesIO()
        torchaudio.save(out_buf, wav, model.sr, format="wav")
        out_buf.seek(0)
        audio_b64 = base64.b64encode(out_buf.read()).decode("utf-8")
        return {"audio": audio_b64}
    except Exception as e:
        logger.error(f"Generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5051, log_level="info")
