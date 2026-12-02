"use client";

import { HugeiconsIcon } from "@hugeicons/react";
import { AudioWave01Icon } from "@hugeicons/core-free-icons";

export interface AudioComparisonPlayerProps {
  /** Object URL (or data URL) of the original noisy `.wav` audio. */
  noisyAudioUrl: string | null;
  /** Object URL (or data URL) of the enhanced `.wav` audio returned by the backend. */
  enhancedAudioUrl: string | null;
  /** Optional label for the active enhancement method. */
  methodLabel?: string;
}

/**
 * Before/after audio playback and `<canvas>` waveform comparison card.
 *
 * TODO (Frontend Engineer - feat/ui-player):
 *  1. Decode `noisyAudioUrl` and `enhancedAudioUrl` into PCM samples using
 *     `AudioContext.decodeAudioData()` for client-side visualization.
 *  2. Render time-domain waveforms (noisy vs. enhanced) on responsive `<canvas>`
 *     elements with playhead progress indicators.
 *  3. Implement synchronized or toggleable A/B playback controls (Play/Pause,
 *     seek scrub, mute/volume, and A/B instant switch between Noisy & Enhanced).
 *  4. Add a "Download Enhanced .wav" button when `enhancedAudioUrl` is available.
 */
export function AudioComparisonPlayer({
  noisyAudioUrl,
  enhancedAudioUrl,
  methodLabel,
}: AudioComparisonPlayerProps) {
  void methodLabel;

  return (
    <section className="rounded-2xl border border-neutral-800 bg-neutral-950 p-6">
      <div className="mb-4 flex items-center gap-2.5">
        <HugeiconsIcon
          icon={AudioWave01Icon}
          size={20}
          className="text-neutral-300"
        />
        <h2 className="text-base font-medium tracking-tight text-white">
          Before / After Waveform &amp; Playback
        </h2>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="flex min-h-36 flex-col justify-between rounded-xl border border-neutral-900 bg-black p-4">
          <span className="text-xs font-medium uppercase tracking-wider text-neutral-400">
            Noisy Input
          </span>
          <p className="text-xs text-neutral-500">
            {noisyAudioUrl ? "Audio loaded" : "No audio uploaded yet"}
          </p>
        </div>

        <div className="flex min-h-36 flex-col justify-between rounded-xl border border-neutral-900 bg-black p-4">
          <span className="text-xs font-medium uppercase tracking-wider text-neutral-400">
            Enhanced Output
          </span>
          <p className="text-xs text-neutral-500">
            {enhancedAudioUrl ? "Enhanced audio ready" : "Run enhancement to preview"}
          </p>
        </div>
      </div>

      <p className="mt-3 text-xs text-neutral-500">
        TODO: Implement &lt;canvas&gt; waveforms, A/B playback, and WAV download in AudioComparisonPlayer.tsx
      </p>
    </section>
  );
}
