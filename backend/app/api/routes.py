"""FastAPI routes for speech enhancement and objective evaluation."""

from typing import Literal

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.dsp.pipeline import run_enhancement_pipeline
from app.schemas.audio import (
    EnhancementParams,
    EnhancementResponse,
    EvaluationMetrics,
)

router = APIRouter(prefix="/api", tags=["speech-enhancement"])


@router.post("/enhance", response_model=EnhancementResponse)
async def enhance_audio(
    file: UploadFile = File(..., description="Noisy single-channel or stereo .wav file."),
    method: Literal["wiener", "spectral_subtraction"] = Form(default="wiener"),
    frame_size: int = Form(default=512),
    hop_size: int = Form(default=256),
    alpha: float = Form(default=0.9),
    spectral_floor: float = Form(default=0.05),
) -> EnhancementResponse:
    """Enhance a noisy .wav audio file using the selected DSP algorithm.

    TODO (Backend API Engineer):
        1. Validate uploaded file extension / MIME type (must be .wav) and non-empty bytes.
        2. Read raw bytes from `await file.read()`.
        3. Construct `EnhancementParams(method=..., frame_size=..., hop_size=..., alpha=..., spectral_floor=...)`
           and validate constraints (e.g., `hop_size <= frame_size`, `frame_size` is power of 2).
        4. Call `enhanced_bytes, metrics_dict = run_enhancement_pipeline(file_bytes, params)`.
        5. Either:
           - Return `EnhancementResponse` with `base64.b64encode(enhanced_bytes).decode("ascii")`
             and `EvaluationMetrics(**metrics_dict)`, OR
           - Return raw `Response(content=enhanced_bytes, media_type="audio/wav")` if streaming WAV bytes.
        6. Handle invalid WAV / DSP exceptions gracefully with appropriate HTTP 400/422/500 responses.
    """
    _ = EnhancementParams(
        method=method,
        frame_size=frame_size,
        hop_size=hop_size,
        alpha=alpha,
        spectral_floor=spectral_floor,
    )
    _ = (file, run_enhancement_pipeline)
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="TODO: Implement POST /api/enhance endpoint.",
    )


@router.post("/evaluate", response_model=EvaluationMetrics)
async def evaluate_audio(
    clean_file: UploadFile = File(..., description="Clean reference .wav file."),
    noisy_file: UploadFile = File(..., description="Noisy input .wav file."),
    enhanced_file: UploadFile = File(..., description="Enhanced output .wav file."),
    frame_size: int = Form(default=512),
) -> EvaluationMetrics:
    """Compute objective SNR and Segmental SNR metrics for an enhancement run.

    TODO (Backend API Engineer & Evaluation Engineer):
        1. Validate that `clean_file`, `noisy_file`, and `enhanced_file` are valid .wav uploads.
        2. Load all three signals via `app.dsp.io_utils.load_wav()`.
        3. Verify matching sample rates and align/truncate signals to equal length if needed.
        4. Compute:
           - `input_snr_db = calculate_snr(clean, noisy)`
           - `output_snr_db = calculate_snr(clean, enhanced)`
           - `segmental_snr_db = calculate_segmental_snr(clean, enhanced, frame_size=frame_size)`
        5. Measure evaluation timing (`processing_time_ms`) and return `EvaluationMetrics`.
    """
    _ = (clean_file, noisy_file, enhanced_file, frame_size)
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="TODO: Implement POST /api/evaluate endpoint.",
    )
