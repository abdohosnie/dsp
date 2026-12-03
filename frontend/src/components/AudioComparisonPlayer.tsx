"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { HugeiconsIcon } from "@hugeicons/react";
import {
  AudioWave01Icon,
  Download01Icon,
  PauseIcon,
  PlayIcon,
} from "@hugeicons/core-free-icons";

export interface AudioComparisonPlayerProps {
  /** Object URL of the original noisy `.wav` audio. */
  noisyAudioUrl: string | null;
  /** Object URL of the enhanced `.wav` audio returned by the backend. */
  enhancedAudioUrl: string | null;
  /** Filename used when downloading the enhanced `.wav` audio. */
  enhancedFileName?: string;
  /** Optional label for the active enhancement method. */
  methodLabel?: string;
}

type TrackKey = "noisy" | "enhanced";

interface DecodedWaveform {
  peaks: Float32Array;
  duration: number;
}

const PEAK_BINS = 160;

async function decodeWaveform(url: string): Promise<DecodedWaveform> {
  const response = await fetch(url);
  const arrayBuffer = await response.arrayBuffer();
  const AudioCtx =
    window.AudioContext ||
    (window as unknown as { webkitAudioContext: typeof AudioContext })
      .webkitAudioContext;
  const ctx = new AudioCtx();
  try {
    const buffer = await ctx.decodeAudioData(arrayBuffer);
    const length = buffer.length;
    const channels = buffer.numberOfChannels;
    const mono = new Float32Array(length);

    for (let ch = 0; ch < channels; ch += 1) {
      const channelData = buffer.getChannelData(ch);
      for (let i = 0; i < length; i += 1) {
        mono[i] += channelData[i] / channels;
      }
    }

    const peaks = new Float32Array(PEAK_BINS);
    const step = Math.max(1, Math.floor(length / PEAK_BINS));
    let maxPeak = 0;

    for (let bin = 0; bin < PEAK_BINS; bin += 1) {
      const start = bin * step;
      const end = Math.min(length, start + step);
      let peak = 0;
      for (let i = start; i < end; i += 1) {
        const abs = Math.abs(mono[i]);
        if (abs > peak) peak = abs;
      }
      peaks[bin] = peak;
      if (peak > maxPeak) maxPeak = peak;
    }

    if (maxPeak > 0) {
      for (let bin = 0; bin < PEAK_BINS; bin += 1) {
        peaks[bin] /= maxPeak;
      }
    }

    return { peaks, duration: buffer.duration };
  } finally {
    await ctx.close();
  }
}

function formatTime(seconds: number): string {
  if (!Number.isFinite(seconds) || seconds < 0) return "0:00.0";
  const mins = Math.floor(seconds / 60);
  const secs = (seconds % 60).toFixed(1).padStart(4, "0");
  return `${mins}:${secs}`;
}

interface WaveformCanvasProps {
  waveform: DecodedWaveform | null;
  progress: number;
  isActive: boolean;
  onSeek: (ratio: number) => void;
  emptyLabel: string;
}

function WaveformCanvas({
  waveform,
  progress,
  isActive,
  onSeek,
  emptyLabel,
}: WaveformCanvasProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [size, setSize] = useState({ width: 0, height: 0 });

  useEffect(() => {
    const el = containerRef.current;
    if (!el || !waveform) return;

    const updateSize = (width: number, height: number) => {
      const nextW = Math.floor(width);
      const nextH = Math.floor(height);
      if (nextW > 0 && nextH > 0) {
        setSize((prev) =>
          prev.width === nextW && prev.height === nextH
            ? prev
            : { width: nextW, height: nextH },
        );
      }
    };

    const initialRect = el.getBoundingClientRect();
    updateSize(initialRect.width, initialRect.height);

    const observer = new ResizeObserver((entries) => {
      const rect = entries[0]?.contentRect;
      if (rect) {
        updateSize(rect.width, rect.height);
      }
    });
    observer.observe(el);
    return () => observer.disconnect();
  }, [waveform]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !waveform || size.width <= 0 || size.height <= 0) return;

    const dpr = window.devicePixelRatio || 1;
    canvas.width = size.width * dpr;
    canvas.height = size.height * dpr;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, size.width, size.height);

    const midY = size.height / 2;
    const maxBarHeight = size.height * 0.84;

    // Subtle center baseline
    ctx.strokeStyle = "#262626";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, midY);
    ctx.lineTo(size.width, midY);
    ctx.stroke();

    const bins = waveform.peaks.length;
    const slotWidth = size.width / bins;
    const barWidth = Math.max(1.25, slotWidth * 0.58);
    const playheadX = Math.max(0, Math.min(1, progress)) * size.width;

    for (let i = 0; i < bins; i += 1) {
      const x = i * slotWidth + (slotWidth - barWidth) / 2;
      const barH = Math.max(2, waveform.peaks[i] * maxBarHeight);
      const y = midY - barH / 2;
      const played = x <= playheadX;

      if (played) {
        ctx.fillStyle = isActive ? "#ffffff" : "#a3a3a3";
      } else {
        ctx.fillStyle = isActive ? "#525252" : "#333333";
      }

      ctx.beginPath();
      ctx.roundRect(x, y, barWidth, barH, 1.5);
      ctx.fill();
    }

    // Playhead cursor
    if (progress > 0 && progress < 1) {
      ctx.strokeStyle = isActive ? "#ffffff" : "#737373";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(playheadX, 4);
      ctx.lineTo(playheadX, size.height - 4);
      ctx.stroke();
    }
  }, [waveform, progress, isActive, size]);

  if (!waveform) {
    return (
      <div className="flex h-24 items-center justify-center rounded-lg border border-dashed border-neutral-900 bg-neutral-950/50 px-3 text-center">
        <p className="text-xs text-neutral-500">{emptyLabel}</p>
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      role="slider"
      tabIndex={0}
      aria-label="Audio waveform seek bar"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(progress * 100)}
      onClick={(e) => {
        const rect = e.currentTarget.getBoundingClientRect();
        if (rect.width <= 0) return;
        const ratio = Math.max(
          0,
          Math.min(1, (e.clientX - rect.left) / rect.width),
        );
        onSeek(ratio);
      }}
      onKeyDown={(e) => {
        if (e.key === "ArrowRight") onSeek(Math.min(1, progress + 0.05));
        if (e.key === "ArrowLeft") onSeek(Math.max(0, progress - 0.05));
      }}
      className="h-24 w-full cursor-pointer select-none overflow-hidden rounded-lg bg-black"
    >
      <canvas ref={canvasRef} className="block h-full w-full" />
    </div>
  );
}

export function AudioComparisonPlayer({
  noisyAudioUrl,
  enhancedAudioUrl,
  enhancedFileName = "enhanced.wav",
  methodLabel,
}: AudioComparisonPlayerProps) {
  const noisyAudioRef = useRef<HTMLAudioElement | null>(null);
  const enhancedAudioRef = useRef<HTMLAudioElement | null>(null);

  const [noisyWaveState, setNoisyWaveState] = useState<{
    url: string;
    wave: DecodedWaveform;
  } | null>(null);
  const [enhancedWaveState, setEnhancedWaveState] = useState<{
    url: string;
    wave: DecodedWaveform;
  } | null>(null);
  const [selectedTrack, setSelectedTrack] = useState<TrackKey>("noisy");
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);

  const noisyWave =
    noisyAudioUrl && noisyWaveState?.url === noisyAudioUrl
      ? noisyWaveState.wave
      : null;
  const enhancedWave =
    enhancedAudioUrl && enhancedWaveState?.url === enhancedAudioUrl
      ? enhancedWaveState.wave
      : null;

  const activeTrack: TrackKey =
    selectedTrack === "enhanced" && enhancedAudioUrl ? "enhanced" : "noisy";

  // Decode noisy waveform when URL changes
  useEffect(() => {
    if (!noisyAudioUrl) return;
    let cancelled = false;

    decodeWaveform(noisyAudioUrl)
      .then((wave) => {
        if (!cancelled) {
          setNoisyWaveState({ url: noisyAudioUrl, wave });
          setIsPlaying(false);
          setCurrentTime(0);
        }
      })
      .catch(() => {
        // Ignore decode failure; empty state remains visible.
      });

    return () => {
      cancelled = true;
    };
  }, [noisyAudioUrl]);

  // Decode enhanced waveform when URL changes
  useEffect(() => {
    if (!enhancedAudioUrl) return;
    let cancelled = false;

    decodeWaveform(enhancedAudioUrl)
      .then((wave) => {
        if (!cancelled) {
          setEnhancedWaveState({ url: enhancedAudioUrl, wave });
          setSelectedTrack("enhanced");
        }
      })
      .catch(() => {
        // Ignore decode failure; empty state remains visible.
      });

    return () => {
      cancelled = true;
    };
  }, [enhancedAudioUrl]);

  const getAudioEl = useCallback(
    (track: TrackKey) =>
      track === "noisy" ? noisyAudioRef.current : enhancedAudioRef.current,
    [],
  );

  // Keep playhead synced while playing
  useEffect(() => {
    if (!isPlaying) return;
    let rafId = 0;
    const tick = () => {
      const el = getAudioEl(activeTrack);
      if (el) {
        setCurrentTime(el.currentTime);
      }
      rafId = window.requestAnimationFrame(tick);
    };
    rafId = window.requestAnimationFrame(tick);
    return () => window.cancelAnimationFrame(rafId);
  }, [isPlaying, activeTrack, getAudioEl]);

  const activeDuration =
    activeTrack === "enhanced"
      ? (enhancedWave?.duration ?? noisyWave?.duration ?? 0)
      : (noisyWave?.duration ?? 0);

  const progress =
    activeDuration > 0 ? Math.min(1, currentTime / activeDuration) : 0;

  const togglePlay = async () => {
    const el = getAudioEl(activeTrack);
    if (!el) return;

    if (isPlaying) {
      el.pause();
      setIsPlaying(false);
      return;
    }

    const otherEl = getAudioEl(activeTrack === "noisy" ? "enhanced" : "noisy");
    otherEl?.pause();

    try {
      await el.play();
      setIsPlaying(true);
    } catch {
      setIsPlaying(false);
    }
  };

  const switchTrack = async (nextTrack: TrackKey) => {
    if (nextTrack === activeTrack) return;
    if (nextTrack === "enhanced" && !enhancedAudioUrl) return;
    if (nextTrack === "noisy" && !noisyAudioUrl) return;

    const currentEl = getAudioEl(activeTrack);
    const nextEl = getAudioEl(nextTrack);
    const savedTime = currentEl ? currentEl.currentTime : currentTime;
    const wasPlaying = isPlaying;

    currentEl?.pause();
    setSelectedTrack(nextTrack);

    if (nextEl) {
      nextEl.currentTime = Math.min(
        savedTime,
        Number.isFinite(nextEl.duration) ? nextEl.duration : savedTime,
      );
      setCurrentTime(nextEl.currentTime);
      if (wasPlaying) {
        try {
          await nextEl.play();
          setIsPlaying(true);
        } catch {
          setIsPlaying(false);
        }
      }
    }
  };

  const handleSeek = (track: TrackKey, ratio: number) => {
    const wave = track === "enhanced" ? enhancedWave : noisyWave;
    if (!wave) return;
    const targetTime = ratio * wave.duration;

    if (noisyAudioRef.current && noisyWave) {
      noisyAudioRef.current.currentTime = Math.min(targetTime, noisyWave.duration);
    }
    if (enhancedAudioRef.current && enhancedWave) {
      enhancedAudioRef.current.currentTime = Math.min(
        targetTime,
        enhancedWave.duration,
      );
    }
    setCurrentTime(targetTime);

    if (track !== activeTrack) {
      void switchTrack(track);
    }
  };

  const hasAnyAudio = Boolean(noisyAudioUrl || enhancedAudioUrl);

  return (
    <section className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4 sm:p-6">
      {/* Hidden native audio elements for synchronized A/B playback */}
      {noisyAudioUrl && (
        <audio
          ref={noisyAudioRef}
          src={noisyAudioUrl}
          preload="auto"
          onEnded={() => {
            if (activeTrack === "noisy") {
              setIsPlaying(false);
              setCurrentTime(0);
            }
          }}
        />
      )}
      {enhancedAudioUrl && (
        <audio
          ref={enhancedAudioRef}
          src={enhancedAudioUrl}
          preload="auto"
          onEnded={() => {
            if (activeTrack === "enhanced") {
              setIsPlaying(false);
              setCurrentTime(0);
            }
          }}
        />
      )}

      <div className="mb-3 flex flex-wrap items-center justify-between gap-2 sm:mb-4">
        <div className="flex items-center gap-2.5">
          <HugeiconsIcon
            icon={AudioWave01Icon}
            size={20}
            strokeWidth={1.5}
            shapeRendering="geometricPrecision"
            className="shrink-0 text-neutral-300"
          />
          <h2 className="text-sm font-medium tracking-tight text-white sm:text-base">
            Before / After Waveform &amp; Playback
          </h2>
        </div>

        {enhancedAudioUrl && (
          <a
            href={enhancedAudioUrl}
            download={enhancedFileName}
            className="inline-flex items-center gap-1.5 rounded-lg border border-neutral-700 bg-black px-2.5 py-1 text-xs font-medium text-white transition hover:border-white"
          >
            <HugeiconsIcon
              icon={Download01Icon}
              size={14}
              strokeWidth={1.5}
              shapeRendering="geometricPrecision"
            />
            Download .wav
          </a>
        )}
      </div>

      {/* Synchronized A/B Transport Bar */}
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-neutral-900 bg-black px-3 py-2.5">
        <div className="flex items-center gap-2.5">
          <button
            type="button"
            disabled={!hasAnyAudio}
            onClick={togglePlay}
            aria-label={isPlaying ? "Pause audio" : "Play audio"}
            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-white text-black transition hover:bg-neutral-200 disabled:cursor-not-allowed disabled:bg-neutral-900 disabled:text-neutral-600"
          >
            <HugeiconsIcon
              icon={isPlaying ? PauseIcon : PlayIcon}
              size={15}
              strokeWidth={2}
              shapeRendering="geometricPrecision"
            />
          </button>

          <span className="font-mono text-xs text-neutral-300">
            {hasAnyAudio && activeDuration > 0
              ? `${formatTime(currentTime)} / ${formatTime(activeDuration)}`
              : "— / —"}
          </span>
        </div>

        <div className="inline-flex rounded-lg border border-neutral-800 bg-neutral-950 p-0.5 text-xs">
          <button
            type="button"
            disabled={!noisyAudioUrl}
            onClick={() => void switchTrack("noisy")}
            className={[
              "rounded-md px-2.5 py-1 font-medium transition disabled:cursor-not-allowed disabled:opacity-40",
              activeTrack === "noisy" && noisyAudioUrl
                ? "bg-white text-black"
                : "text-neutral-400 hover:text-white",
            ].join(" ")}
          >
            A · Noisy
          </button>
          <button
            type="button"
            disabled={!enhancedAudioUrl}
            onClick={() => void switchTrack("enhanced")}
            className={[
              "rounded-md px-2.5 py-1 font-medium transition disabled:cursor-not-allowed disabled:opacity-40",
              activeTrack === "enhanced" && enhancedAudioUrl
                ? "bg-white text-black"
                : "text-neutral-400 hover:text-white",
            ].join(" ")}
          >
            B · Enhanced
          </button>
        </div>
      </div>

      {/* Dual Interactive Waveforms */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4">
        <div
          className={[
            "flex min-w-0 flex-col gap-2.5 rounded-xl border bg-black p-3.5 transition sm:p-4",
            activeTrack === "noisy" && noisyAudioUrl
              ? "border-neutral-600"
              : "border-neutral-900",
          ].join(" ")}
        >
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-medium uppercase tracking-wider text-neutral-400">
              Noisy Input (A)
            </span>
            {noisyWave && (
              <span className="font-mono text-[11px] text-neutral-500">
                {formatTime(noisyWave.duration)}
              </span>
            )}
          </div>
          <WaveformCanvas
            waveform={noisyWave}
            progress={progress}
            isActive={activeTrack === "noisy"}
            onSeek={(ratio) => handleSeek("noisy", ratio)}
            emptyLabel="Upload a .wav file to inspect its waveform"
          />
        </div>

        <div
          className={[
            "flex min-w-0 flex-col gap-2.5 rounded-xl border bg-black p-3.5 transition sm:p-4",
            activeTrack === "enhanced" && enhancedAudioUrl
              ? "border-neutral-600"
              : "border-neutral-900",
          ].join(" ")}
        >
          <div className="flex items-center justify-between gap-2">
            <span className="truncate text-xs font-medium uppercase tracking-wider text-neutral-400">
              Enhanced Output (B)
              {methodLabel ? ` · ${methodLabel.replace("_", " ")}` : ""}
            </span>
            {enhancedWave && (
              <span className="font-mono text-[11px] text-neutral-500">
                {formatTime(enhancedWave.duration)}
              </span>
            )}
          </div>
          <WaveformCanvas
            waveform={enhancedWave}
            progress={progress}
            isActive={activeTrack === "enhanced"}
            onSeek={(ratio) => handleSeek("enhanced", ratio)}
            emptyLabel="Run enhancement to compare output waveform"
          />
        </div>
      </div>
    </section>
  );
}
