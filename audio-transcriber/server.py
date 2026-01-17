"""
FunASR Audio Intelligence Service
=================================
A production-ready FastAPI microservice for ASR and Speaker Diarization
using Alibaba's FunASR model.
"""

import os
import tempfile
import uuid
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# FunASR imports
from funasr import AutoModel

# ============================================================================
# Configuration
# ============================================================================

# Default hotwords for recognition enhancement
DEFAULT_HOTWORDS = "BTA报销 OEO审计 预算控制 知识图谱 费控系统 ERP集成"

# Temporary upload directory
TEMP_DIR = "/tmp/audio_uploads"
os.makedirs(TEMP_DIR, exist_ok=True)


# ============================================================================
# Global Model Instance
# ============================================================================

model: AutoModel | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Load models on startup, cleanup on shutdown.
    """
    global model
    
    print("🚀 Initializing FunASR models...")
    print("   - ASR Model: paraformer-zh")
    print("   - VAD Model: fsmn-vad")
    print("   - Punctuation Model: ct-punc")
    print("   - Speaker Model: cam++")
    
    # 检测设备：优先 GPU，如果有问题则回退 CPU
    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"   - Device: {device}")
    
    try:
        model = AutoModel(
            model="paraformer-zh",           # ASR model
            vad_model="fsmn-vad",            # Voice Activity Detection
            punc_model="ct-punc",            # Punctuation restoration
            spk_model="cam++",               # Speaker Diarization (说话人分离)
            device=device,                   # 显式指定设备
        )
        print("✅ All models loaded successfully!")
    except Exception as e:
        print(f"⚠️ GPU loading failed ({e}), trying CPU...")
        try:
            model = AutoModel(
                model="paraformer-zh",
                vad_model="fsmn-vad",
                punc_model="ct-punc",
                spk_model="cam++",
                device="cpu",
            )
            print("✅ Models loaded on CPU!")
        except Exception as e2:
            print(f"❌ Failed to load models: {e2}")
            raise
    
    yield
    
    # Cleanup on shutdown
    print("👋 Shutting down FunASR service...")
    model = None


# ============================================================================
# FastAPI Application
# ============================================================================

app = FastAPI(
    title="FunASR Audio Intelligence Service",
    description="Production-ready ASR and Speaker Diarization API",
    version="1.0.0",
    lifespan=lifespan,
)


# ============================================================================
# Response Models
# ============================================================================

class TranscriptSegment(BaseModel):
    """A single transcription segment with speaker info."""
    speaker_id: str
    text: str
    start: float
    end: float
    duration: float


class TranscriptionResponse(BaseModel):
    """Full transcription response."""
    status: str
    segments: list[TranscriptSegment]
    total_duration: float
    speaker_count: int


# ============================================================================
# Helper Functions
# ============================================================================

def parse_funasr_output(raw_result: list[dict[str, Any]]) -> list[TranscriptSegment]:
    """
    Parse the raw FunASR output and return clean structured segments.
    
    FunASR returns a complex nested structure. This function extracts:
    - Text content
    - Time stamps (start/end in seconds)
    - Speaker IDs
    """
    segments = []
    
    if not raw_result or len(raw_result) == 0:
        return segments
    
    result = raw_result[0]
    
    # Handle case where sentence-level info is available
    if "sentence_info" in result:
        for sentence in result["sentence_info"]:
            # Extract speaker ID (default to "speaker_0" if not present)
            spk = sentence.get("spk", 0)
            speaker_id = f"speaker_{spk}"
            
            # Extract timestamps (convert ms to seconds)
            start_ms = sentence.get("start", 0)
            end_ms = sentence.get("end", 0)
            start = start_ms / 1000.0
            end = end_ms / 1000.0
            duration = end - start
            
            # Extract text
            text = sentence.get("text", "").strip()
            
            if text:  # Only add non-empty segments
                segments.append(TranscriptSegment(
                    speaker_id=speaker_id,
                    text=text,
                    start=round(start, 3),
                    end=round(end, 3),
                    duration=round(duration, 3),
                ))
    
    # Fallback: if no sentence_info, use the raw text
    elif "text" in result:
        segments.append(TranscriptSegment(
            speaker_id="speaker_0",
            text=result["text"],
            start=0.0,
            end=0.0,
            duration=0.0,
        ))
    
    return segments


def cleanup_temp_file(file_path: str) -> None:
    """Safely remove a temporary file."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"⚠️ Warning: Failed to cleanup temp file {file_path}: {e}")


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with service info."""
    return {
        "service": "FunASR Audio Intelligence Service",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "transcribe": "POST /transcribe",
            "health": "GET /health",
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for container orchestration."""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {"status": "healthy", "model_loaded": True}


@app.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(..., description="Audio file to transcribe"),
    hotwords: str | None = None,
):
    """
    Transcribe an audio file with speaker diarization.
    
    Accepts common audio formats: WAV, MP3, M4A, FLAC, etc.
    Returns structured JSON with speaker-labeled segments.
    
    Parameters:
    - file: Audio file (multipart/form-data)
    - hotwords: Optional custom hotwords (space-separated)
    
    Returns:
    - Structured transcription with speaker IDs, timestamps, and text
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not initialized")
    
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Generate unique temp file path
    file_extension = os.path.splitext(file.filename)[1] or ".wav"
    temp_filename = f"{uuid.uuid4()}{file_extension}"
    temp_path = os.path.join(TEMP_DIR, temp_filename)
    
    try:
        # Save uploaded file
        content = await file.read()
        with open(temp_path, "wb") as f:
            f.write(content)
        
        print(f"📁 Processing file: {file.filename} (saved to {temp_path})")
        
        # Use custom hotwords if provided, otherwise use default
        active_hotwords = hotwords if hotwords else DEFAULT_HOTWORDS
        
        # Run FunASR inference
        # batch_size_s=200 适合 8-12GB 显存，可根据需要调整
        # 更小的值 = 更少显存占用，但处理稍慢
        result = model.generate(
            input=temp_path,
            batch_size_s=200,  # 适合 12GB GPU，如 RTX 5070 Ti
            hotword=active_hotwords,
        )
        
        # Parse the result
        segments = parse_funasr_output(result)
        
        # Calculate statistics
        total_duration = max((s.end for s in segments), default=0.0)
        unique_speakers = set(s.speaker_id for s in segments)
        
        print(f"✅ Transcription complete: {len(segments)} segments, {len(unique_speakers)} speakers")
        
        return TranscriptionResponse(
            status="success",
            segments=segments,
            total_duration=round(total_duration, 3),
            speaker_count=len(unique_speakers),
        )
    
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {str(e)}"
        )
    
    finally:
        # Always cleanup temp file
        cleanup_temp_file(temp_path)


# ============================================================================
# Error Handlers
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global error handler for unexpected exceptions."""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "detail": str(exc),
        }
    )


# ============================================================================
# Local Development Entry Point
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print("🎙️  FunASR Audio Intelligence Service")
    print("=" * 60)
    print("Starting development server...")
    print("API Docs: http://localhost:8080/docs")
    print("=" * 60)
    
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
    )
