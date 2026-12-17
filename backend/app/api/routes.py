"""FastAPI routes for speech enhancement and objective evaluation."""

import base64
import time
from typing import Literal

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError

from app.api.security import validate_wav_upload
from app.dsp.io_utils import load_wav
from app.dsp.metrics import calculate_segmental_snr, calculate_snr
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
    file: UploadFile = File(
        ..., description="Noisy single-channel or stereo .wav file."
    ),
    method: Literal["wiener", "spectral_subtraction"] = Form(default="wiener"),
    frame_size: int = Form(default=512),
    hop_size: int = Form(default=256),
    alpha: float = Form(default=0.9),
    spectral_floor: float = Form(default=0.05),
) -> EnhancementResponse:
    """Enhance a noisy .wav audio file using the selected DSP algorithm."""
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

    try:
        enhanced_bytes, metrics_dict = run_enhancement_pipeline(
            file_bytes, params
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return EnhancementResponse(
        audio_base64=base64.b64encode(enhanced_bytes).decode("ascii"),
        metrics=EvaluationMetrics(**metrics_dict),
    )


@router.post("/evaluate", response_model=EvaluationMetrics)
async def evaluate_audio(
    clean_file: UploadFile = File(..., description="Clean reference .wav file."),
    noisy_file: UploadFile = File(..., description="Noisy input .wav file."),
    enhanced_file: UploadFile = File(
        ..., description="Enhanced output .wav file."
    ),
    frame_size: int = Form(default=512, ge=MIN_FRAME_SIZE, le=MAX_FRAME_SIZE),
) -> EvaluationMetrics:
    """Compute objective SNR and Segmental SNR metrics for an enhancement run."""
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

    start_time = time.perf_counter()
    try:
        clean_sr, clean_sig = load_wav(clean_bytes)
        noisy_sr, noisy_sig = load_wav(noisy_bytes)
        enhanced_sr, enhanced_sig = load_wav(enhanced_bytes)

        if not (clean_sr == noisy_sr == enhanced_sr):
            raise ValueError(
                f"Sample rates must match (clean={clean_sr} Hz, "
                f"noisy={noisy_sr} Hz, enhanced={enhanced_sr} Hz)."
            )

        input_snr_db = calculate_snr(clean_sig, noisy_sig)
        output_snr_db = calculate_snr(clean_sig, enhanced_sig)
        segmental_snr_db = calculate_segmental_snr(
            clean_sig, enhanced_sig, frame_size=frame_size
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    processing_time_ms = (time.perf_counter() - start_time) * 1000.0
    return EvaluationMetrics(
        input_snr_db=input_snr_db,
        output_snr_db=output_snr_db,
        segmental_snr_db=segmental_snr_db,
        processing_time_ms=processing_time_ms,
    )
