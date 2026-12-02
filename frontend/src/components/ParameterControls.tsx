"use client";

import { HugeiconsIcon } from "@hugeicons/react";
import { SlidersHorizontalIcon } from "@hugeicons/core-free-icons";
import type { EnhancementParams } from "@/types/dsp";

export interface ParameterControlsProps {
  /** Current DSP enhancement parameter values. */
  params: EnhancementParams;
  /** Callback invoked when any parameter changes. */
  onChange: (nextParams: EnhancementParams) => void;
  /** Callback invoked when the user triggers enhancement (`POST /api/enhance`). */
  onEnhance: () => void;
  /** Whether an enhancement request is currently in flight. */
  isProcessing?: boolean;
  /** Whether enhancement can be triggered (e.g., a `.wav` file is loaded). */
  canEnhance?: boolean;
}

/**
 * DSP method selector and parameter sliders card.
 *
 * TODO (Frontend Engineer - feat/ui-controls):
 *  1. Add a segmented toggle or select control for `params.method`:
 *     - `"wiener"` (Wiener Filter)
 *     - `"spectral_subtraction"` (Spectral Subtraction)
 *  2. Add controlled inputs/sliders with live numeric readouts:
 *     - `frame_size`: Discrete power-of-2 options (`256`, `512`, `1024`, `2048`)
 *     - `hop_size`: Valid hop values <= `frame_size` (e.g., `frame_size / 2` or `frame_size / 4`)
 *     - `alpha`: Range slider (`0.00` to `1.00`, step `0.01`)
 *     - `spectral_floor`: Range slider (`0.00` to `0.50`, step `0.01`)
 *  3. Add a "Reset to Defaults" button and an "Enhance Audio" primary CTA button
 *     wired to `onEnhance` with loading state when `isProcessing` is true.
 */
export function ParameterControls({
  params,
  onChange,
  onEnhance,
  isProcessing = false,
  canEnhance = false,
}: ParameterControlsProps) {
  void onChange;
  void onEnhance;
  void isProcessing;
  void canEnhance;

  return (
    <section className="rounded-2xl border border-neutral-800 bg-neutral-950 p-6">
      <div className="mb-4 flex items-center gap-2.5">
        <HugeiconsIcon
          icon={SlidersHorizontalIcon}
          size={20}
          className="text-neutral-300"
        />
        <h2 className="text-base font-medium tracking-tight text-white">
          DSP Parameters
        </h2>
      </div>

      <div className="space-y-3 text-sm text-neutral-400">
        <div className="flex items-center justify-between rounded-xl border border-neutral-900 bg-black px-3.5 py-2.5">
          <span>Method</span>
          <span className="font-mono text-xs text-white">{params.method}</span>
        </div>
        <div className="flex items-center justify-between rounded-xl border border-neutral-900 bg-black px-3.5 py-2.5">
          <span>Frame / Hop Size</span>
          <span className="font-mono text-xs text-white">
            {params.frame_size} / {params.hop_size}
          </span>
        </div>
        <div className="flex items-center justify-between rounded-xl border border-neutral-900 bg-black px-3.5 py-2.5">
          <span>Alpha / Spectral Floor</span>
          <span className="font-mono text-xs text-white">
            {params.alpha} / {params.spectral_floor}
          </span>
        </div>
        <p className="pt-1 text-xs text-neutral-500">
          TODO: Implement method selector, sliders, and Enhance CTA in ParameterControls.tsx
        </p>
      </div>
    </section>
  );
}
