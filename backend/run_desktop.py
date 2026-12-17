"""Standalone desktop launcher for the PyInstaller Windows executable.

Double-clicking the built `.exe` starts the local FastAPI server (serving both
the DSP API and the bundled Next.js static frontend) and automatically opens
the workbench in the user's default web browser.
"""

import os
from pathlib import Path
import socket
import sys
import threading
import time
import webbrowser

import uvicorn


def _resolve_frontend_dist() -> Path:
    """Locate the bundled static Next.js build (`frontend_dist`)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "frontend_dist"
    return Path(__file__).resolve().parent.parent / "frontend" / "out"


def _pick_port(preferred: int = 8000) -> int:
    """Return `preferred` if available on 127.0.0.1, otherwise an ephemeral port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind(("127.0.0.1", preferred))
            return preferred
        except OSError:
            sock.bind(("127.0.0.1", 0))
            return int(sock.getsockname()[1])


def _open_browser_later(url: str, delay_sec: float = 1.2) -> None:
    """Open the workbench URL in the default browser once Uvicorn is listening."""
    time.sleep(delay_sec)
    try:
        webbrowser.open(url)
    except Exception:
        pass


def main() -> None:
    frontend_dist = _resolve_frontend_dist()
    if frontend_dist.is_dir():
        os.environ["FRONTEND_DIST_DIR"] = str(frontend_dist)

    port = int(os.environ.get("DSP_PORT", "0")) or _pick_port(8000)
    url = f"http://127.0.0.1:{port}"

    print("=" * 60)
    print("  Single-Channel Speech Enhancement (DSP Workbench)")
    print(f"  Running locally at: {url}")
    print(f"  Health dashboard : {url}/health")
    print("  Close this window (or press Ctrl+C) to stop the app.")
    print("=" * 60)

    if os.environ.get("DSP_NO_BROWSER", "").lower() not in ("1", "true", "yes"):
        threading.Thread(
            target=_open_browser_later, args=(url,), daemon=True
        ).start()

    from app.main import app  # Imported after setting FRONTEND_DIST_DIR

    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")


if __name__ == "__main__":
    main()
