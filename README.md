# Single-Channel Speech Enhancement (DSP Team Project)

A university Digital Signal Processing (DSP) monorepo implementing **single-channel speech enhancement (background noise removal)** from first principles. It pairs a **Python (FastAPI)** DSP backend with a **Next.js (TypeScript + Tailwind CSS)** web workbench for uploading noisy `.wav` audio, tuning enhancement parameters, comparing before/after waveforms with synchronized A/B playback, and inspecting objective SNR metrics.

---

## Quick Start — How to Run

### Option A: Standalone Windows Executable (No Python or Node.js Required)

1. Download **`SpeechEnhancementDSP.exe`** (or the release archive) from the **[GitHub Releases (`v1.0-milestone1`)](https://github.com/abdohosnie/dsp/releases/latest)** page.
2. **Double-click `SpeechEnhancementDSP.exe`** — the app starts locally and automatically opens the full workbench in your default browser at `http://127.0.0.1:8000` (and `/health` for live 15/15 diagnostics).
3. Drop `samples/commentary_noisy_fan.wav` (real speech + stationary fan noise) or `samples/noisy_fan_speech_sample.wav` into **Audio Input (.wav)**.
4. *(Optional)* Expand **Optional Clean Reference (.wav)** and select `samples/commentary_clean.wav` (or `samples/clean_speech_sample.wav`) to compute before/after **Input SNR**, **Output SNR**, and **Segmental SNR**.
5. Pick **Spectral Subtraction** (or **Wiener Filter**) — use `Frame Size = 2048` / `Hop Size = 1024` for the `44.1 kHz` commentary clip (or click **Load Schema Defaults** for the `16 kHz` fixture) — and click **Enhance Audio**.

To rebuild the standalone `.exe` from source (Windows PowerShell):
```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_exe.ps1
```
This exports the static Next.js frontend, bundles it into `dist_release/SpeechEnhancementDSP.exe` via PyInstaller, and copies `samples/` + `RUN_ME.txt` alongside it.

---

### Option B: Run Locally in Dev Mode (2 Terminals)

> [!IMPORTANT]
> **This is a monorepo (`backend/` + `frontend/`).**
> Do **not** run `pnpm dev` or `uvicorn` from the root folder — you need **2 terminals** running at the same time (one for the Python backend, one for the Next.js frontend).

### Prerequisites
- **Python 3.11+** (`python --version`)
- **Node.js 20+** (`node -v`) and **pnpm** (`pnpm -v`)

### Terminal 1 — Start the FastAPI Backend (`http://localhost:8000`)

**Windows (PowerShell):**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Terminal 2 — Start the Next.js Frontend (`http://localhost:3000`)

```bash
cd frontend
pnpm install
pnpm dev
```

*(Shortcut from the repo root: `pnpm --dir frontend dev`)*

### URLs to Open Once Both Are Running

| URL | What You'll See |
| :--- | :--- |
| `http://localhost:3000` | **Main Workbench** — Upload `.wav`, tune DSP parameters, A/B waveform playback, and SNR metrics |
| `http://localhost:3000/health` | **Live DSP & API Health Dashboard** — Real-time probe status (`Ready`, `Not Implemented`, `Error`) and exact error messages for every backend DSP function & route |
| `http://localhost:8000/health` | Raw JSON health & per-function probe payload from FastAPI |
| `http://localhost:8000/docs` | Interactive FastAPI Swagger UI |

> [!TIP]
> **Running tests & checks before pushing:**
> - Backend unit tests: `cd backend && pytest`
> - Frontend typecheck & lint: `cd frontend && pnpm exec tsc --noEmit && pnpm lint`

### Optional Environment Variables
- **Backend**: `ALLOWED_ORIGINS` (comma-separated CORS origins, defaults to `http://localhost:3000`)
- **Frontend** (`frontend/.env.local`): `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`

---

## Strict Academic DSP Rules

> [!CAUTION]
> All core DSP algorithms **must be implemented from scratch using NumPy**.

- **No prebuilt denoising or audio-processing libraries**: Do **not** install or import `noisereduce`, `librosa`, `pydub`, `torchaudio`, `soundfile`, `scipy.signal.wiener`, `scipy.signal.stft`, or similar high-level audio/DSP toolkits.
- **No `numpy.fft` inside the solution**: Core FFT/IFFT is implemented from scratch (iterative radix-2 Cooley-Tukey in `stft.py`); `numpy.fft` is used **only** inside `tests/test_dsp.py` to verify accuracy.
- **Strictly allowed backend dependencies**:
  - `fastapi`, `uvicorn[standard]`, `python-multipart` (API server & file upload)
  - `numpy` (all DSP math, FFTs, windowing, filtering, and SNR computation)
  - `scipy` (**ONLY** `scipy.io.wavfile` for reading/writing `.wav` PCM files)
  - `pytest` (unit testing)
- **Single-channel (mono) input**: Stereo `.wav` inputs must be downmixed to mono before processing.
- **Frequency-domain pipeline**: `load_wav` → `stft` → `noise_estimation` → `spectral_subtraction` / `wiener_filter` → `istft` → `save_wav`.

---

## API Protection & Data Validation

Both the frontend and backend enforce strict input guardrails:

- **WAV Upload Validation** (`backend/app/api/security.py` & `frontend/src/components/AudioUploader.tsx`):
  - Enforces `.wav` extension, WAV MIME type (`415`), non-empty body (`400`), **25 MB** max upload cap (`413`), and **RIFF/WAVE magic-byte verification** (`400`) to reject renamed non-WAV files before decoding.
- **Strict Parameter Validation** (`backend/app/schemas/audio.py`):
  - `extra="forbid"` rejects unknown fields.
  - `frame_size` must be a power of 2 in `[64, 4096]`.
  - `hop_size` must satisfy `1 <= hop_size <= frame_size`.
  - `alpha` and `spectral_floor` must be finite floats in `[0.0, 1.0]`.
- **Rate Limiting & Security Headers** (`backend/app/api/security.py`, `backend/app/main.py`):
  - Per-IP sliding-window rate limiter (`30 req/60s` on `/api/*`, `120 req/60s` on `/health`, returning HTTP `429` with `Retry-After`).
  - Standard security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store`).
  - 30-second client request timeout (`AbortSignal.timeout`) and global backend exception handler (no leaked stack traces).

---

## Repository Structure

```text
dsp/
├── README.md
├── .gitignore
├── scripts/
│   └── build_exe.ps1                # One-command PyInstaller standalone Windows .exe builder
├── samples/                         # Demo WAV files (real speech + synthetic fan-noise pairs)
│   ├── commentary_clean.wav
│   ├── commentary_noisy_fan.wav
│   ├── clean_speech_sample.wav
│   └── noisy_fan_speech_sample.wav
├── backend/
│   ├── requirements.txt
│   ├── run_desktop.py               # Standalone .exe entry point (serves UI + opens browser)
│   ├── app/
│   │   ├── main.py                  # FastAPI app, CORS, middleware, and live GET /health DSP probes
│   │   ├── api/
│   │   │   ├── routes.py            # POST /api/enhance & POST /api/evaluate
│   │   │   └── security.py          # WAV header/size validator, rate limiter, security headers
│   │   ├── schemas/audio.py         # Strict Pydantic schemas (EnhancementParams, EvaluationMetrics)
│   │   └── dsp/
│   │       ├── io_utils.py
│   │       ├── stft.py
│   │       ├── noise_estimation.py
│   │       ├── filters.py
│   │       ├── metrics.py
│   │       └── pipeline.py
│   └── tests/test_dsp.py
└── frontend/
    ├── package.json
    └── src/
        ├── app/
        │   ├── globals.css          # Dark monochrome theme + Google Sans / Google Sans Code
        │   ├── layout.tsx
        │   ├── page.tsx             # Main responsive workbench
        │   ├── health/page.tsx      # Live DSP & API diagnostics dashboard (/health)
        │   └── api/health/route.ts  # Server-side proxy to backend GET /health
        ├── components/
        │   ├── AudioUploader.tsx
        │   ├── ParameterControls.tsx
        │   ├── AudioComparisonPlayer.tsx
        │   ├── MetricsPanel.tsx
        │   └── ui/                  # Custom monochrome UI primitives
        │       ├── Button.tsx
        │       ├── NumberInput.tsx
        │       ├── Slider.tsx
        │       ├── Checkbox.tsx
        │       ├── RadioGroup.tsx
        │       └── index.ts
        ├── lib/api.ts
        └── types/dsp.ts
```

---

## Team Task Breakdown (5 Members)

All core modules are mapped clearly to each team member below. Open `http://localhost:3000/health` and click **Re-run Probes** to inspect the live status of all 15 DSP functions & API endpoints:

| Member | Name & Student ID | Role | Assigned Files | Contributions / Task Checklist |
| :--- | :--- | :--- | :--- | :--- |
| **Member 1** | **Seif Sayed Mohamed Alnawawy**<br>`2023170286` | STFT & Reconstruction | `backend/app/dsp/stft.py`<br>`backend/tests/test_dsp.py` | - Implemented Hann & Hamming windows from scratch (`create_window`)<br>- Implemented `stft()` & Overlap-Add `istft()` with COLA normalization and from-scratch radix-2 Cooley-Tukey FFT/IFFT<br>- Verified reconstruction (`test_stft_istft_reconstruction`) & FFT accuracy |
| **Member 2** | **Mohamed Gamal Saber Mohamed**<br>`2023170487` | Audio I/O & Noise Estimation | `backend/app/dsp/io_utils.py`<br>`backend/app/dsp/noise_estimation.py`<br>`backend/tests/test_dsp.py` | - Implemented `load_wav()` (stereo-to-mono downmix, `float32 [-1.0, 1.0]` normalization) and `save_wav()` (anti-clipping 16-bit PCM WAV)<br>- Implemented `estimate_initial_noise()`, `detect_voice_activity()`, and `update_noise_estimate()`<br>- Added & passed WAV I/O and noise adaptation unit tests |
| **Member 3** | **Muhammad Abd ElGhaffar Abbas ElSobky**<br>`2023170514` | Enhancement Filters | `backend/app/dsp/filters.py`<br>`backend/tests/test_dsp.py` | - Implemented Boll's `spectral_subtraction()` with over-subtraction factor and spectral floor<br>- Implemented `wiener_filter()` with a-posteriori / a-priori SNR gain per bin and minimum gain floor |
| **Member 4** | **Baraa Abdullah Fathy Othman**<br>`2023170135` | Metrics & DSP Pipeline | `backend/app/dsp/metrics.py`<br>`backend/app/dsp/pipeline.py`<br>`backend/tests/test_dsp.py` | - Implemented global `calculate_snr()` and frame-level `calculate_segmental_snr()`<br>- Wired `load_wav` → `stft` → `noise_estimation` → filter → `istft` → `save_wav` in `run_enhancement_pipeline()` with latency timing (`processing_time_ms`)<br>- Verified SNR improvement on noisy synthetic signals |
| **Member 5** | **Abdelrahman Hosnie**<br>`2021170290` | Web App & APIs | `backend/app/api/routes.py`<br>`backend/app/api/security.py`<br>`frontend/` | - Implemented `POST /api/enhance` and `POST /api/evaluate` with WAV magic-byte/size validation, Pydantic constraints, and rate limiting<br>- Built the responsive Next.js workbench, custom monochrome UI kit (`components/ui/`), live `/health` diagnostics dashboard, and `src/lib/api.ts` |

---

## Git Branching & Workflow Convention

Always branch from `main` using descriptive prefixes so teammates can work in parallel without merge conflicts:

- **DSP modules**: `feat/dsp-io`, `feat/dsp-stft`, `feat/dsp-noise-estimation`, `feat/dsp-spectral-subtraction`, `feat/dsp-wiener`, `feat/dsp-metrics`
- **Backend API**: `feat/api-enhance`, `feat/api-evaluate`
- **Frontend UI**: `feat/ui-uploader`, `feat/ui-controls`, `feat/ui-player`, `feat/ui-metrics`
- **Bug fixes & tests**: `fix/<short-description>`, `test/<module-name>`
- **Documentation**: `docs/<short-description>`

Before opening a Pull Request:
1. Ensure no forbidden audio/DSP libraries were added to `backend/requirements.txt` or imported in Python files.
2. Run `pytest` in `backend/` and `pnpm exec tsc --noEmit && pnpm lint && pnpm build` in `frontend/`.
