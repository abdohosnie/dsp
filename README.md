# Single-Channel Speech Enhancement (DSP Team Project)

A university Digital Signal Processing (DSP) monorepo implementing **single-channel speech enhancement (background noise removal)** from first principles. It pairs a **Python (FastAPI)** DSP backend with a **Next.js (TypeScript + Tailwind CSS)** web interface for uploading noisy `.wav` audio, tuning enhancement parameters, comparing before/after waveforms, and inspecting objective SNR metrics.

---

## Strict Academic DSP Rules

> [!IMPORTANT]
> All core DSP algorithms **must be implemented from scratch using NumPy**.

- **No prebuilt denoising or audio-processing libraries**: Do **not** install or import `noisereduce`, `librosa`, `pydub`, `torchaudio`, `soundfile`, `scipy.signal.wiener`, `scipy.signal.stft`, or similar high-level audio/DSP toolkits.
- **Strictly allowed backend dependencies**:
  - `fastapi`, `uvicorn[standard]`, `python-multipart` (API server & file upload)
  - `numpy` (all DSP math, FFTs, windowing, filtering, and SNR computation)
  - `scipy` (**ONLY** `scipy.io.wavfile` for reading/writing `.wav` PCM files)
  - `pytest` (unit testing)
- **Single-channel (mono) input**: Stereo `.wav` inputs must be downmixed to mono before processing.
- **Frequency-domain pipeline**: `load_wav` → `stft` → `noise_estimation` → `spectral_subtraction` / `wiener_filter` → `istft` → `save_wav`.

---

## Repository Structure

```text
speech-enhancement-dsp/
├── README.md
├── .gitignore
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── api/routes.py
│   │   ├── schemas/audio.py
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
        │   ├── layout.tsx
        │   └── page.tsx
        ├── components/
        │   ├── AudioUploader.tsx
        │   ├── ParameterControls.tsx
        │   ├── AudioComparisonPlayer.tsx
        │   └── MetricsPanel.tsx
        ├── lib/api.ts
        └── types/dsp.ts
```

---

## Local Setup

### Prerequisites
- **Python 3.11+**
- **Node.js 20+** and **pnpm**

### 1. Backend (`backend/`)

```bash
cd backend

# Create and activate a virtual environment
# Windows (PowerShell):
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS / Linux:
# python3 -m venv .venv
# source .venv/bin/activate

# Install strictly allowed dependencies
pip install -r requirements.txt

# Start the FastAPI dev server (http://localhost:8000)
uvicorn app.main:app --reload --port 8000
```

Verify the server is running by visiting `http://localhost:8000/health` (returns `{"status": "ok"}`) or interactive API docs at `http://localhost:8000/docs`.

Run unit tests:
```bash
pytest
```

### 2. Frontend (`frontend/`)

```bash
cd frontend

# Install dependencies
pnpm install

# Start the Next.js dev server (http://localhost:3000)
pnpm dev
```

Optionally configure the backend URL by creating `frontend/.env.local`:
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

---

## Team Task Breakdown

| Module / Path | Owner Role | TODO Checklist |
| :--- | :--- | :--- |
| `backend/app/dsp/io_utils.py` | DSP Core Engineer | - Read `.wav` bytes via `scipy.io.wavfile.read`<br>- Convert stereo to mono and normalize to `float32` in `[-1.0, 1.0]`<br>- Prevent clipping and write 16-bit PCM `.wav` bytes via `scipy.io.wavfile.write` |
| `backend/app/dsp/stft.py` | DSP Core Engineer | - Implement Hann & Hamming window functions from scratch<br>- Implement `stft()` (zero-padding, framing, windowing, `np.fft.rfft`)<br>- Implement `istft()` (`np.fft.irfft` + Overlap-Add with COLA window normalization)<br>- Verify near-perfect reconstruction in `tests/test_dsp.py` |
| `backend/app/dsp/noise_estimation.py` | Noise & VAD Engineer | - Implement `estimate_initial_noise()` from initial noise-only frames<br>- Implement energy/SNR-based `detect_voice_activity()`<br>- Implement exponential smoothing in `update_noise_estimate()` for non-stationary noise |
| `backend/app/dsp/filters.py` | Enhancement Filter Engineer | - Implement Boll's `spectral_subtraction()` with over-subtraction factor and spectral floor<br>- Implement `wiener_filter()` with a-posteriori / a-priori SNR gain per frequency bin and minimum gain floor |
| `backend/app/dsp/metrics.py` | Evaluation & QA Engineer | - Implement global `calculate_snr()` in dB<br>- Implement frame-by-frame `calculate_segmental_snr()` across active speech frames<br>- Add unit tests in `tests/test_dsp.py` verifying SNR improvement on synthetic noisy signals |
| `backend/app/dsp/pipeline.py` & `backend/app/api/routes.py` | Backend API Engineer | - Wire `load_wav` → `stft` → `noise_estimation` → filter → `istft` → `save_wav` in `run_enhancement_pipeline()`<br>- Measure processing latency (`processing_time_ms`)<br>- Complete `POST /api/enhance` and `POST /api/evaluate` endpoints with file validation and error handling |
| `frontend/` (`components/`, `lib/api.ts`, `app/page.tsx`) | Frontend Engineer | - Implement drag-and-drop `.wav` upload in `AudioUploader.tsx`<br>- Build method selector and parameter sliders in `ParameterControls.tsx`<br>- Implement Web Audio / `<canvas>` waveform & before/after playback in `AudioComparisonPlayer.tsx`<br>- Display SNR & latency cards in `MetricsPanel.tsx`<br>- Wire `enhanceAudio()` and `evaluateAudio()` in `lib/api.ts` |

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
2. Run `pytest` in `backend/` and `pnpm build` in `frontend/`.
