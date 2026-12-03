"""API input validation, WAV header verification, rate limiting, and security headers."""

from collections import defaultdict, deque
import time
from typing import Awaitable, Callable

from fastapi import HTTPException, Request, Response, UploadFile, status
from starlette.middleware.base import BaseHTTPMiddleware

MAX_WAV_BYTES = 25 * 1024 * 1024  # 25 MB per uploaded .wav file
MIN_WAV_HEADER_BYTES = 44
ALLOWED_WAV_CONTENT_TYPES = {
    "",
    "audio/wav",
    "audio/x-wav",
    "audio/wave",
    "audio/vnd.wave",
    "application/octet-stream",
}


async def validate_wav_upload(
    upload: UploadFile,
    *,
    field_name: str = "file",
    max_bytes: int = MAX_WAV_BYTES,
) -> bytes:
    """Validate an uploaded `.wav` file (extension, MIME, size, and RIFF/WAVE magic bytes).

    Returns:
        Validated raw WAV bytes ready to pass into `load_wav()`.

    Raises:
        HTTPException: 400 on invalid extension/header, 413 if file exceeds `max_bytes`,
            415 on unsupported MIME type.
    """
    filename = (upload.filename or "").strip()
    if not filename.lower().endswith(".wav"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid '{field_name}': only .wav files are accepted.",
        )

    content_type = (upload.content_type or "").split(";")[0].strip().lower()
    if content_type not in ALLOWED_WAV_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=(
                f"Unsupported media type '{content_type}' for '{field_name}'. "
                "Expected audio/wav."
            ),
        )

    # Read up to max_bytes + 1 so oversized uploads are rejected without buffering gigabytes
    data = await upload.read(max_bytes + 1)
    if len(data) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Uploaded file '{field_name}' is empty.",
        )

    if len(data) > max_bytes:
        limit_mb = max_bytes // (1024 * 1024)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Uploaded file '{field_name}' exceeds the {limit_mb} MB limit.",
        )

    if (
        len(data) < MIN_WAV_HEADER_BYTES
        or data[0:4] != b"RIFF"
        or data[8:12] != b"WAVE"
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"File '{field_name}' does not have a valid RIFF/WAVE header. "
                "Please upload an uncompressed PCM .wav file."
            ),
        )

    return data


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple in-memory sliding-window rate limiter per client IP."""

    def __init__(
        self,
        app,
        *,
        api_max_requests: int = 30,
        health_max_requests: int = 120,
        window_seconds: int = 60,
    ) -> None:
        super().__init__(app)
        self.api_max_requests = api_max_requests
        self.health_max_requests = health_max_requests
        self.window_seconds = window_seconds
        self._buckets: dict[tuple[str, str], deque[float]] = defaultdict(deque)

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.method == "OPTIONS":
            return await call_next(request)

        path = request.url.path
        if path.startswith("/api/"):
            scope = "api"
            limit = self.api_max_requests
        elif path == "/health":
            scope = "health"
            limit = self.health_max_requests
        else:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        key = (client_ip, scope)
        now = time.monotonic()
        cutoff = now - self.window_seconds

        bucket = self._buckets[key]
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()

        if len(bucket) >= limit:
            retry_after = max(1, int(self.window_seconds - (now - bucket[0])))
            return Response(
                content=(
                    f'{{"detail":"Rate limit exceeded ({limit} requests per '
                    f'{self.window_seconds}s). Retry in {retry_after}s."}}'
                ),
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                media_type="application/json",
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                },
            )

        bucket.append(now)
        remaining = max(0, limit - len(bucket))
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach standard HTTP security headers to all API responses."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api/") or request.url.path == "/health":
            response.headers["Cache-Control"] = "no-store"
        return response
