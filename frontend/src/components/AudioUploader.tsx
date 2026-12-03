"use client";

import { useEffect, useRef, useState } from "react";
import { HugeiconsIcon } from "@hugeicons/react";
import {
  AlertCircleIcon,
  ArrowDown01Icon,
  ArrowRight02Icon,
  ArrowUp01Icon,
  Cancel01Icon,
  CloudUploadIcon,
  FileAudioIcon,
} from "@hugeicons/core-free-icons";
import type { AudioFileMetadata } from "@/types/dsp";

export interface AudioUploaderProps {
  /** Currently selected noisy `.wav` file, if any. */
  selectedFile: File | null;
  /** Callback invoked when the user selects or drops a valid `.wav` file. */
  onFileSelect: (file: File | null) => void;
  /** Optional reference clean `.wav` file for SNR evaluation. */
  referenceFile?: File | null;
  /** Optional callback for selecting a clean reference `.wav` file. */
  onReferenceSelect?: (file: File | null) => void;
  /** Disable file interactions while DSP processing is running. */
  disabled?: boolean;
}

const MAX_WAV_BYTES = 25 * 1024 * 1024; // Matches backend MAX_WAV_BYTES (25 MB)

function isWavExtension(file: File): boolean {
  return file.name.toLowerCase().endsWith(".wav");
}

async function validateWavFileClient(file: File): Promise<string | null> {
  if (!isWavExtension(file)) {
    return `"${file.name}" is not a .wav file. Please upload a .wav audio file.`;
  }
  if (file.size === 0) {
    return `"${file.name}" is empty (0 bytes).`;
  }
  if (file.size > MAX_WAV_BYTES) {
    return `"${file.name}" exceeds the 25 MB upload limit (${formatBytes(file.size)}).`;
  }
  if (file.size < 44) {
    return `"${file.name}" is too small to be a valid PCM .wav file.`;
  }

  // Verify RIFF....WAVE magic bytes before sending to backend
  const header = new Uint8Array(await file.slice(0, 12).arrayBuffer());
  const riff = String.fromCharCode(header[0], header[1], header[2], header[3]);
  const wave = String.fromCharCode(header[8], header[9], header[10], header[11]);
  if (riff !== "RIFF" || wave !== "WAVE") {
    return `"${file.name}" does not have a valid RIFF/WAVE header. Please upload an uncompressed PCM .wav file.`;
  }

  return null;
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatDuration(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = (seconds % 60).toFixed(1).padStart(4, "0");
  return `${mins}:${secs}`;
}

async function inspectWavMetadata(file: File): Promise<AudioFileMetadata> {
  const arrayBuffer = await file.arrayBuffer();
  const AudioCtx =
    window.AudioContext ||
    (window as unknown as { webkitAudioContext: typeof AudioContext })
      .webkitAudioContext;
  const ctx = new AudioCtx();
  try {
    const decoded = await ctx.decodeAudioData(arrayBuffer.slice(0));
    return {
      name: file.name,
      sizeBytes: file.size,
      durationSec: decoded.duration,
      sampleRate: decoded.sampleRate,
      channels: decoded.numberOfChannels,
    };
  } finally {
    await ctx.close();
  }
}

export function AudioUploader({
  selectedFile,
  onFileSelect,
  referenceFile = null,
  onReferenceSelect,
  disabled = false,
}: AudioUploaderProps) {
  const noisyInputRef = useRef<HTMLInputElement | null>(null);
  const referenceInputRef = useRef<HTMLInputElement | null>(null);

  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [metadataState, setMetadataState] = useState<{
    file: File;
    info: AudioFileMetadata;
  } | null>(null);
  const [showReferenceSlot, setShowReferenceSlot] = useState(false);
  const [refError, setRefError] = useState<string | null>(null);

  const metadata =
    selectedFile && metadataState?.file === selectedFile
      ? metadataState.info
      : null;

  useEffect(() => {
    if (!selectedFile) return;
    let cancelled = false;

    inspectWavMetadata(selectedFile)
      .then((info) => {
        if (!cancelled) setMetadataState({ file: selectedFile, info });
      })
      .catch(() => {
        if (!cancelled) {
          setError(
            "Could not decode WAV header in browser. Verify the file is valid PCM .wav.",
          );
        }
      });

    return () => {
      cancelled = true;
    };
  }, [selectedFile]);

  const handleNoisyCandidate = async (file: File | undefined) => {
    if (!file || disabled) return;
    const validationError = await validateWavFileClient(file);
    if (validationError) {
      setError(validationError);
      if (noisyInputRef.current) noisyInputRef.current.value = "";
      return;
    }
    setError(null);
    onFileSelect(file);
  };

  const handleReferenceCandidate = async (file: File | undefined) => {
    if (!file || disabled || !onReferenceSelect) return;
    const validationError = await validateWavFileClient(file);
    if (validationError) {
      setRefError(validationError);
      if (referenceInputRef.current) referenceInputRef.current.value = "";
      return;
    }
    setRefError(null);
    onReferenceSelect(file);
  };

  return (
    <section className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4 sm:p-6">
      <div className="mb-3 flex items-center justify-between gap-2 sm:mb-4">
        <div className="flex items-center gap-2.5">
          <HugeiconsIcon
            icon={CloudUploadIcon}
            size={20}
            strokeWidth={1.5}
            shapeRendering="geometricPrecision"
            className="shrink-0 text-neutral-300"
          />
          <h2 className="text-sm font-medium tracking-tight text-white sm:text-base">
            Audio Input (.wav)
          </h2>
        </div>

        {selectedFile && (
          <button
            type="button"
            disabled={disabled}
            onClick={() => {
              setError(null);
              if (noisyInputRef.current) noisyInputRef.current.value = "";
              onFileSelect(null);
            }}
            className="inline-flex items-center gap-1 rounded-lg border border-neutral-800 px-2 py-1 text-xs text-neutral-400 transition hover:border-neutral-700 hover:text-white disabled:opacity-40"
          >
            <HugeiconsIcon
              icon={Cancel01Icon}
              size={14}
              strokeWidth={1.5}
              shapeRendering="geometricPrecision"
            />
            Clear
          </button>
        )}
      </div>

      <input
        ref={noisyInputRef}
        type="file"
        accept=".wav,audio/wav,audio/x-wav"
        disabled={disabled}
        className="hidden"
        onChange={(e) => handleNoisyCandidate(e.target.files?.[0])}
      />

      <div
        role="button"
        tabIndex={disabled ? -1 : 0}
        aria-disabled={disabled}
        onClick={() => !disabled && noisyInputRef.current?.click()}
        onKeyDown={(e) => {
          if (!disabled && (e.key === "Enter" || e.key === " ")) {
            e.preventDefault();
            noisyInputRef.current?.click();
          }
        }}
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled) setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setIsDragging(false);
          handleNoisyCandidate(e.dataTransfer.files?.[0]);
        }}
        className={[
          "group flex min-h-36 cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed p-4 text-center transition sm:min-h-40 sm:p-6",
          disabled ? "cursor-not-allowed opacity-50" : "",
          isDragging
            ? "border-white bg-neutral-900/70"
            : selectedFile
              ? "border-neutral-700 bg-black hover:border-neutral-500"
              : "border-neutral-800 bg-black/60 hover:border-neutral-600 hover:bg-neutral-950",
        ].join(" ")}
      >
        {selectedFile ? (
          <div className="flex w-full flex-col items-center gap-2.5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-neutral-800 bg-neutral-950 text-white">
              <HugeiconsIcon
                icon={FileAudioIcon}
                size={20}
                strokeWidth={1.5}
                shapeRendering="geometricPrecision"
              />
            </div>
            <p className="max-w-full break-all text-sm font-medium text-white">
              {selectedFile.name}
            </p>
            <div className="flex flex-wrap items-center justify-center gap-1.5 font-mono text-[11px] text-neutral-400">
              <span className="rounded-md border border-neutral-800 bg-neutral-950 px-2 py-0.5">
                {formatBytes(selectedFile.size)}
              </span>
              {metadata && (
                <>
                  <span className="rounded-md border border-neutral-800 bg-neutral-950 px-2 py-0.5">
                    {formatDuration(metadata.durationSec)}
                  </span>
                  <span className="rounded-md border border-neutral-800 bg-neutral-950 px-2 py-0.5">
                    {(metadata.sampleRate / 1000).toFixed(1)} kHz
                  </span>
                  <span className="inline-flex items-center gap-1 rounded-md border border-neutral-800 bg-neutral-950 px-2 py-0.5">
                    {metadata.channels === 1 ? (
                      "Mono"
                    ) : metadata.channels === 2 ? (
                      <>
                        <span>Stereo</span>
                        <HugeiconsIcon
                          icon={ArrowRight02Icon}
                          size={12}
                          strokeWidth={1.75}
                          shapeRendering="geometricPrecision"
                        />
                        <span>Mono</span>
                      </>
                    ) : (
                      `${metadata.channels} ch`
                    )}
                  </span>
                </>
              )}
            </div>
            <p className="text-[11px] text-neutral-500">
              Click or drop another .wav file to replace
            </p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-neutral-800 bg-neutral-950 text-neutral-300 transition group-hover:border-neutral-700 group-hover:text-white">
              <HugeiconsIcon
                icon={CloudUploadIcon}
                size={20}
                strokeWidth={1.5}
                shapeRendering="geometricPrecision"
              />
            </div>
            <p className="text-sm text-neutral-200">
              Drop a noisy <span className="font-mono text-white">.wav</span> file here
            </p>
            <p className="text-xs text-neutral-500">
              or click to browse · mono or stereo PCM WAV
            </p>
          </div>
        )}
      </div>

      {error && (
        <div
          role="alert"
          className="mt-3 flex items-start gap-2 rounded-xl border border-red-900/70 bg-red-950/30 px-3 py-2 text-xs text-red-300"
        >
          <HugeiconsIcon
            icon={AlertCircleIcon}
            size={16}
            strokeWidth={1.5}
            shapeRendering="geometricPrecision"
            className="mt-0.5 shrink-0 text-red-400"
          />
          <span>{error}</span>
        </div>
      )}

      {onReferenceSelect && (
        <div className="mt-4 border-t border-neutral-900 pt-3.5">
          <button
            type="button"
            onClick={() => setShowReferenceSlot((prev) => !prev)}
            className="flex w-full items-center justify-between text-left text-xs text-neutral-400 transition hover:text-white"
          >
            <span className="flex items-center gap-2">
              <span>Optional Clean Reference (.wav) for SNR Evaluation</span>
              {referenceFile && (
                <span className="rounded-full border border-emerald-900 bg-emerald-950/60 px-2 py-0.5 font-mono text-[10px] text-emerald-400">
                  Loaded
                </span>
              )}
            </span>
            <HugeiconsIcon
              icon={showReferenceSlot ? ArrowUp01Icon : ArrowDown01Icon}
              size={16}
              strokeWidth={1.5}
              shapeRendering="geometricPrecision"
              className="shrink-0"
            />
          </button>

          {showReferenceSlot && (
            <div className="mt-3 space-y-2">
              <input
                ref={referenceInputRef}
                type="file"
                accept=".wav,audio/wav,audio/x-wav"
                disabled={disabled}
                className="hidden"
                onChange={(e) => handleReferenceCandidate(e.target.files?.[0])}
              />

              <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-neutral-800 bg-black px-3.5 py-2.5">
                <div className="min-w-0 flex-1">
                  <p className="truncate text-xs text-neutral-300">
                    {referenceFile
                      ? referenceFile.name
                      : "No clean reference selected"}
                  </p>
                  {referenceFile && (
                    <p className="font-mono text-[11px] text-neutral-500">
                      {formatBytes(referenceFile.size)}
                    </p>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    disabled={disabled}
                    onClick={() => referenceInputRef.current?.click()}
                    className="rounded-lg border border-neutral-700 bg-neutral-950 px-2.5 py-1 text-xs font-medium text-white transition hover:border-neutral-500 disabled:opacity-40"
                  >
                    {referenceFile ? "Replace" : "Choose .wav"}
                  </button>
                  {referenceFile && (
                    <button
                      type="button"
                      disabled={disabled}
                      onClick={() => {
                        setRefError(null);
                        if (referenceInputRef.current) {
                          referenceInputRef.current.value = "";
                        }
                        onReferenceSelect(null);
                      }}
                      className="rounded-lg border border-neutral-800 p-1 text-neutral-400 transition hover:border-neutral-700 hover:text-white disabled:opacity-40"
                      aria-label="Remove clean reference file"
                    >
                      <HugeiconsIcon
                        icon={Cancel01Icon}
                        size={14}
                        strokeWidth={1.5}
                        shapeRendering="geometricPrecision"
                      />
                    </button>
                  )}
                </div>
              </div>

              {refError && (
                <p className="text-xs text-red-400">{refError}</p>
              )}
            </div>
          )}
        </div>
      )}
    </section>
  );
}
