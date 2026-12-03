"""FastAPI routes for speech enhancement and objective evaluation."""

from typing import Literal

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError

from app.api.security import validate_wav_upload
from app.dsp.pipeline import run_enhancement_pipeline
from app.schemas.audio import (
    EnhancementParams,
    EnhancementResponse,
    EvaluationMetrics,
    MAX_FRAME_SIZE,
    MIN_FRAME_SIZE,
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

    Input validation (WAV extension, MIME type, 25 MB size cap, RIFF/WAVE magic bytes,
    and Pydantic `EnhancementParams` constraints) is enforced before the DSP pipeline runs.

    TODO (Member 5 - Web App & APIs):
        1. Call `enhanced_bytes, metrics_dict = run_enhancement_pipeline(file_bytes, params)`.
        2. Encode `enhanced_bytes` as base64 (`base64.b64encode(enhanced_bytes).decode("ascii")`).
        3. Return `EnhancementResponse(audio_base64=..., metrics=EvaluationMetrics(**metrics_dict))`.
        4. Catch `ValueError` from `load_wav` / DSP validation and return HTTP 400.
    """
    file_bytes = await validate_wav_upload(file, field_name="file")

    try:
        params = EnhancementParams(
            method=method,
            frame_size=frame_size,
            hop_size=hop_size,
            alpha=alpha,
            spectral_floor=spectral_floor,
        )
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=exc.errors(include_url=False),
        ) from exc

    _ = (file_bytes, params, run_enhancement_pipeline)
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="TODO: Implement POST /api/enhance endpoint.",
    )


@router.post("/evaluate", response_model=EvaluationMetrics)
async def evaluate_audio(
    clean_file: UploadFile = File(..., description="Clean reference .wav file."),
    noisy_file: UploadFile = File(..., description="Noisy input .wav file."),
    enhanced_file: UploadFile = File(..., description="Enhanced output .wav file."),
    frame_size: int = Form(default=512, ge=MIN_FRAME_SIZE, le=MAX_FRAME_SIZE),
) -> EvaluationMetrics:
    """Compute objective SNR and Segmental SNR metrics for an enhancement run.

    Input validation (WAV extension, MIME type, 25 MB size cap, RIFF/WAVE magic bytes,
    and power-of-2 `frame_size`) is enforced on all three uploaded files.

    TODO (Member 5 - Web App & APIs):
        1. Load all three signals via `app.dsp.io_utils.load_wav()`.
        2. Verify matching sample rates and align/truncate signals to equal length if needed.
        3. Compute:
           - `input_snr_db = calculate_snr(clean, noisy)`
           - `output_snr_db = calculate_snr(clean, enhanced)`
           - `segmental_snr_db = calculate_segmental_snr(clean, enhanced, frame_size=frame_size)`
        4. Measure evaluation timing (`processing_time_ms`) and return `EvaluationMetrics`.
    """
    if frame_size <= 0 or (frame_size & (frame_size - 1)) != 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="frame_size must be a power of 2 between 64 and 4096.",
        )

    clean_bytes = await validate_wav_upload(clean_file, field_name="clean_file")
    noisy_bytes = await validate_wav_upload(noisy_file, field_name="noisy_file")
    enhanced_bytes = await validate_wav_upload(
        enhanced_file, field_name="enhanced_file"
    )

    _ = (clean_bytes, noisy_bytes, enhanced_bytes, frame_size)
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="TODO: Implement POST /api/evaluate endpoint.",
    )
