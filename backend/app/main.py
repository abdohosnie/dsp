"""FastAPI application entry point."""

from collections.abc import Callable
from datetime import datetime, timezone
import io
import os
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from scipy.io import wavfile

from app.api.routes import router as api_router
from app.api.security import RateLimitMiddleware, SecurityHeadersMiddleware
from app.dsp import filters, io_utils, metrics, noise_estimation, pipeline, stft
from app.schemas.audio import EnhancementParams

app = FastAPI(
    title="Single-Channel Speech Enhancement DSP API",
    description=(
        "University DSP project backend implementing single-channel background "
        "noise removal from scratch using NumPy."
    ),
    version="0.1.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    RateLimitMiddleware,
    api_max_requests=30,
    health_max_requests=120,
    window_seconds=60,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Accept"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    _request: Request,
    _exc: Exception,
) -> JSONResponse:
    """Prevent leaking raw stack traces to API callers."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error while processing audio request."},
    )


app.include_router(api_router)


def _probe_callable(
    *,
    name: str,
    module: str,
    file_path: str,
    fn: Callable[[], Any],
) -> dict[str, Any]:
    """Execute a tiny in-memory probe to report real implementation status."""
    try:
        fn()
        return {
            "name": name,
            "module": module,
            "file": file_path,
            "status": "ready",
            "error": None,
        }
    except NotImplementedError as exc:
        return {
            "name": name,
            "module": module,
            "file": file_path,
            "status": "not_implemented",
            "error": str(exc) or f"{name} is not implemented yet.",
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "name": name,
            "module": module,
            "file": file_path,
            "status": "error",
            "error": f"{type(exc).__name__}: {exc}",
        }


def _make_probe_wav_bytes() -> bytes:
    """Create a minimal valid 16-bit mono WAV payload in memory for live probes."""
    buf = io.BytesIO()
    wavfile.write(buf, 16000, np.zeros(512, dtype=np.int16))
    return buf.getvalue()


def _collect_health_checks() -> list[dict[str, Any]]:
    """Run live probes against every DSP function and API route."""
    dummy_wav_bytes = _make_probe_wav_bytes()
    dummy_signal = np.zeros(512, dtype=np.float32)
    dummy_window = np.ones(64, dtype=np.float32)
    dummy_stft = np.zeros((33, 4), dtype=np.complex64)
    dummy_mag = np.ones((33, 12), dtype=np.float32)
    dummy_power = np.ones(33, dtype=np.float32)
    dummy_params = EnhancementParams()

    checks: list[dict[str, Any]] = [
        _probe_callable(
            name="load_wav",
            module="I/O Utils",
            file_path="backend/app/dsp/io_utils.py",
            fn=lambda: io_utils.load_wav(dummy_wav_bytes),
        ),
        _probe_callable(
            name="save_wav",
            module="I/O Utils",
            file_path="backend/app/dsp/io_utils.py",
            fn=lambda: io_utils.save_wav(16000, dummy_signal),
        ),
        _probe_callable(
            name="create_window",
            module="STFT",
            file_path="backend/app/dsp/stft.py",
            fn=lambda: stft.create_window(64, "hann"),
        ),
        _probe_callable(
            name="stft",
            module="STFT",
            file_path="backend/app/dsp/stft.py",
            fn=lambda: stft.stft(dummy_signal, 64, 32, dummy_window),
        ),
        _probe_callable(
            name="istft",
            module="STFT",
            file_path="backend/app/dsp/stft.py",
            fn=lambda: stft.istft(dummy_stft, 32, dummy_window, 512),
        ),
        _probe_callable(
            name="estimate_initial_noise",
            module="Noise Estimation",
            file_path="backend/app/dsp/noise_estimation.py",
            fn=lambda: noise_estimation.estimate_initial_noise(dummy_mag, 4),
        ),
        _probe_callable(
            name="detect_voice_activity",
            module="Noise Estimation",
            file_path="backend/app/dsp/noise_estimation.py",
            fn=lambda: noise_estimation.detect_voice_activity(
                dummy_power, dummy_power, 1.5
            ),
        ),
        _probe_callable(
            name="update_noise_estimate",
            module="Noise Estimation",
            file_path="backend/app/dsp/noise_estimation.py",
            fn=lambda: noise_estimation.update_noise_estimate(
                dummy_power, dummy_power, 0.9
            ),
        ),
        _probe_callable(
            name="spectral_subtraction",
            module="Enhancement Filters",
            file_path="backend/app/dsp/filters.py",
            fn=lambda: filters.spectral_subtraction(
                dummy_mag, dummy_power, 1.0, 0.05
            ),
        ),
        _probe_callable(
            name="wiener_filter",
            module="Enhancement Filters",
            file_path="backend/app/dsp/filters.py",
            fn=lambda: filters.wiener_filter(dummy_mag, dummy_power, 0.05),
        ),
        _probe_callable(
            name="calculate_snr",
            module="Evaluation Metrics",
            file_path="backend/app/dsp/metrics.py",
            fn=lambda: metrics.calculate_snr(dummy_signal, dummy_signal),
        ),
        _probe_callable(
            name="calculate_segmental_snr",
            module="Evaluation Metrics",
            file_path="backend/app/dsp/metrics.py",
            fn=lambda: metrics.calculate_segmental_snr(
                dummy_signal, dummy_signal, 64
            ),
        ),
        _probe_callable(
            name="run_enhancement_pipeline",
            module="Pipeline",
            file_path="backend/app/dsp/pipeline.py",
            fn=lambda: pipeline.run_enhancement_pipeline(
                dummy_wav_bytes, dummy_params
            ),
        ),
    ]

    # Inspect route bytecode names for HTTP_501_NOT_IMPLEMENTED stubs
    # (works both in source dev mode and inside frozen PyInstaller executables).
    from app.api import routes as api_routes_module

    for route_name, endpoint_fn in (
        ("POST /api/enhance", api_routes_module.enhance_audio),
        ("POST /api/evaluate", api_routes_module.evaluate_audio),
    ):
        try:
            if "HTTP_501_NOT_IMPLEMENTED" in endpoint_fn.__code__.co_names:
                checks.append(
                    {
                        "name": route_name,
                        "module": "API Routes",
                        "file": "backend/app/api/routes.py",
                        "status": "not_implemented",
                        "error": f"HTTP 501 Not Implemented — {route_name} is still a stub.",
                    }
                )
            else:
                checks.append(
                    {
                        "name": route_name,
                        "module": "API Routes",
                        "file": "backend/app/api/routes.py",
                        "status": "ready",
                        "error": None,
                    }
                )
        except Exception as exc:  # noqa: BLE001
            checks.append(
                {
                    "name": route_name,
                    "module": "API Routes",
                    "file": "backend/app/api/routes.py",
                    "status": "error",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )

    return checks


def _build_health_payload(request: Request) -> dict[str, Any]:
    """Build the live health & DSP probe report payload."""
    checks = _collect_health_checks()
    summary = {
        "total": len(checks),
        "ready": sum(1 for c in checks if c["status"] == "ready"),
        "not_implemented": sum(
            1 for c in checks if c["status"] == "not_implemented"
        ),
        "error": sum(1 for c in checks if c["status"] == "error"),
    }
    base_url = str(request.base_url).rstrip("/")
    return {
        "reachable": True,
        "backendUrl": base_url,
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "checks": checks,
        "connectionError": None,
    }


def _get_frontend_dist_dir() -> Path | None:
    raw = os.getenv("FRONTEND_DIST_DIR", "").strip()
    if not raw:
        return None
    path = Path(raw)
    return path if path.is_dir() else None


@app.get("/api/health", tags=["health"])
async def api_health_check(request: Request) -> dict[str, Any]:
    """Return live service health and per-function DSP diagnostics as JSON."""
    return _build_health_payload(request)


@app.get("/health", tags=["health"])
async def health_check(request: Request):
    """Serve the `/health` HTML dashboard in standalone mode, or JSON for API clients."""
    frontend_dist = _get_frontend_dist_dir()
    accept = request.headers.get("accept", "")
    if frontend_dist is not None and "text/html" in accept:
        for candidate in (
            frontend_dist / "health" / "index.html",
            frontend_dist / "health.html",
        ):
            if candidate.is_file():
                return FileResponse(candidate)

    return _build_health_payload(request)


# Mount bundled static Next.js frontend when running as a standalone desktop executable
_frontend_dist = _get_frontend_dist_dir()
if _frontend_dist is not None:
    _next_static = _frontend_dist / "_next"
    if _next_static.is_dir():
        app.mount(
            "/_next",
            StaticFiles(directory=str(_next_static)),
            name="next-static",
        )

    @app.get("/", include_in_schema=False)
    async def serve_frontend_index() -> FileResponse:
        return FileResponse(_frontend_dist / "index.html")

    @app.get("/{asset_path:path}", include_in_schema=False)
    async def serve_frontend_asset(asset_path: str):
        # Never shadow API endpoints
        if asset_path.startswith("api/"):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"detail": "Not Found"},
            )
        candidate = (_frontend_dist / asset_path).resolve()
        dist_root = _frontend_dist.resolve()
        if (
            str(candidate).startswith(str(dist_root))
            and candidate.is_file()
        ):
            return FileResponse(candidate)
        if (
            str(candidate).startswith(str(dist_root))
            and (candidate / "index.html").is_file()
        ):
            return FileResponse(candidate / "index.html")
        return FileResponse(_frontend_dist / "index.html")
