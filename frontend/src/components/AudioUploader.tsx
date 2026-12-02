"use client";

import { HugeiconsIcon } from "@hugeicons/react";
import { CloudUploadIcon } from "@hugeicons/core-free-icons";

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

/**
 * Drag-and-drop and click-to-browse `.wav` audio uploader card.
 *
 * TODO (Frontend Engineer - feat/ui-uploader):
 *  1. Implement drag-and-drop event handlers (`onDragOver`, `onDragLeave`, `onDrop`)
 *     with visual highlight state.
 *  2. Add hidden `<input type="file" accept=".wav,audio/wav" />` triggered by clicking
 *     the dropzone.
 *  3. Validate file extension/MIME type (`.wav` only) and display inline error messages.
 *  4. Display selected file metadata (filename, file size, optional duration via Web Audio API)
 *     and a clear/remove button.
 *  5. Optionally provide a secondary upload slot for a clean reference `.wav` file used
 *     by `POST /api/evaluate`.
 */
export function AudioUploader({
  selectedFile,
  onFileSelect,
  referenceFile,
  onReferenceSelect,
  disabled = false,
}: AudioUploaderProps) {
  void onFileSelect;
  void referenceFile;
  void onReferenceSelect;
  void disabled;

  return (
    <section className="rounded-2xl border border-neutral-800 bg-neutral-950 p-6">
      <div className="mb-4 flex items-center gap-2.5">
        <HugeiconsIcon
          icon={CloudUploadIcon}
          size={20}
          className="text-neutral-300"
        />
        <h2 className="text-base font-medium tracking-tight text-white">
          Audio Input (.wav)
        </h2>
      </div>

      <div className="flex min-h-40 flex-col items-center justify-center rounded-xl border border-dashed border-neutral-800 bg-black/60 p-6 text-center">
        <p className="text-sm text-neutral-300">
          {selectedFile ? selectedFile.name : "Drop a mono or stereo .wav file here"}
        </p>
        <p className="mt-1 text-xs text-neutral-500">
          TODO: Implement drag-and-drop and file picker in AudioUploader.tsx
        </p>
      </div>
    </section>
  );
}
