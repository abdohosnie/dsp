"use client";

import { HugeiconsIcon } from "@hugeicons/react";
import {
  AlertCircleIcon,
  CheckmarkCircle02Icon,
  RotateLeft01Icon,
  SlidersHorizontalIcon,
  SparklesIcon,
} from "@hugeicons/core-free-icons";
import {
  Button,
  NumberInput,
  RadioGroup,
  Slider,
  type RadioOption,
} from "@/components/ui";
import type { EnhancementMethod, EnhancementParams } from "@/types/dsp";

export interface EnhanceButtonFeedback {
  type: "success" | "error";
  label: string;
  detail?: string;
}

export interface ParameterControlsProps {
  /** Current DSP enhancement parameter values (unset until user chooses). */
  params: Partial<EnhancementParams>;
  /** Callback invoked when any parameter changes. */
  onChange: (nextParams: Partial<EnhancementParams>) => void;
  /** Callback invoked when the user triggers enhancement (`POST /api/enhance`). */
  onEnhance: () => void;
  /** Whether an enhancement request is currently in flight. */
  isProcessing?: boolean;
  /** Whether a noisy `.wav` file is currently loaded. */
  hasFile?: boolean;
  /** Inline feedback shown directly on/below the Enhance button after a run. */
  feedback?: EnhanceButtonFeedback | null;
}

const FRAME_SIZE_OPTIONS = [256, 512, 1024, 2048] as const;

const METHOD_OPTIONS: Array<RadioOption<EnhancementMethod>> = [
  {
    value: "wiener",
    label: "Wiener Filter",
    description: "A-priori / a-posteriori SNR gain",
  },
  {
    value: "spectral_subtraction",
    label: "Spectral Subtraction",
    description: "Boll's subtraction + spectral floor",
  },
];

export function isParamsComplete(
  params: Partial<EnhancementParams>,
): params is EnhancementParams {
  return (
    (params.method === "wiener" || params.method === "spectral_subtraction") &&
    typeof params.frame_size === "number" &&
    params.frame_size > 0 &&
    typeof params.hop_size === "number" &&
    params.hop_size > 0 &&
    params.hop_size <= params.frame_size &&
    typeof params.alpha === "number" &&
    params.alpha >= 0 &&
    params.alpha <= 1 &&
    typeof params.spectral_floor === "number" &&
    params.spectral_floor >= 0 &&
    params.spectral_floor <= 1
  );
}

export function ParameterControls({
  params,
  onChange,
  onEnhance,
  isProcessing = false,
  hasFile = false,
  feedback = null,
}: ParameterControlsProps) {
  const hasAnyParam = Object.values(params).some((v) => v !== undefined);
  const complete = isParamsComplete(params);
  const canSubmit = hasFile && complete && !isProcessing;

  const hopOptions = params.frame_size
    ? [
        Math.floor(params.frame_size / 4),
        Math.floor(params.frame_size / 2),
        params.frame_size,
      ]
    : [];

  const overlapPct =
    params.frame_size && params.hop_size
      ? Math.round((1 - params.hop_size / params.frame_size) * 100)
      : null;

  const handleLoadSchemaDefaults = () => {
    onChange({
      method: "wiener",
      frame_size: 512,
      hop_size: 256,
      alpha: 0.9,
      spectral_floor: 0.05,
    });
  };

  return (
    <section className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4 sm:p-6">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <HugeiconsIcon
            icon={SlidersHorizontalIcon}
            size={20}
            strokeWidth={1.5}
            shapeRendering="geometricPrecision"
            className="shrink-0 text-neutral-300"
          />
          <h2 className="text-sm font-medium tracking-tight text-white sm:text-base">
            DSP Parameters
          </h2>
        </div>

        <div className="flex items-center gap-1.5">
          <Button
            variant="secondary"
            size="xs"
            disabled={isProcessing}
            onClick={handleLoadSchemaDefaults}
          >
            Load Schema Defaults
          </Button>
          {hasAnyParam && (
            <Button
              variant="ghost"
              size="xs"
              disabled={isProcessing}
              onClick={() => onChange({})}
              aria-label="Clear parameters"
            >
              <HugeiconsIcon
                icon={RotateLeft01Icon}
                size={13}
                strokeWidth={1.5}
                shapeRendering="geometricPrecision"
              />
              Reset
            </Button>
          )}
        </div>
      </div>

      <div className="space-y-4" suppressHydrationWarning>
        {/* Enhancement Method (Custom RadioGroup) */}
        <div>
          <span className="mb-2 block text-xs font-medium text-neutral-400">
            Enhancement Method
          </span>
          <RadioGroup
            name="Enhancement Method"
            value={params.method}
            onChange={(method) => onChange({ ...params, method })}
            options={METHOD_OPTIONS}
            disabled={isProcessing}
            columns={2}
          />
        </div>

        {/* Frame Size */}
        <div>
          <div className="mb-2 flex items-center justify-between text-xs">
            <span className="font-medium text-neutral-400">
              Frame Size (samples)
            </span>
            <span className="font-mono text-white">
              {params.frame_size ?? "—"}
            </span>
          </div>
          <div className="grid grid-cols-4 gap-2">
            {FRAME_SIZE_OPTIONS.map((size) => {
              const active = params.frame_size === size;
              return (
                <Button
                  key={size}
                  variant={active ? "primary" : "secondary"}
                  size="sm"
                  disabled={isProcessing}
                  onClick={() => {
                    const nextHop =
                      params.hop_size && params.hop_size <= size
                        ? params.hop_size
                        : undefined;
                    onChange({
                      ...params,
                      frame_size: size,
                      hop_size: nextHop,
                    });
                  }}
                  className="font-mono"
                >
                  {size}
                </Button>
              );
            })}
          </div>
        </div>

        {/* Hop Size */}
        <div>
          <div className="mb-2 flex items-center justify-between text-xs">
            <span className="font-medium text-neutral-400">
              Hop Size (stride)
            </span>
            <span className="font-mono text-white">
              {params.hop_size != null
                ? `${params.hop_size}${overlapPct != null ? ` (${overlapPct}% overlap)` : ""}`
                : "—"}
            </span>
          </div>
          {params.frame_size ? (
            <div className="grid grid-cols-3 gap-2">
              {hopOptions.map((hop) => {
                const active = params.hop_size === hop;
                return (
                  <Button
                    key={hop}
                    variant={active ? "primary" : "secondary"}
                    size="sm"
                    disabled={isProcessing}
                    onClick={() => onChange({ ...params, hop_size: hop })}
                    className="font-mono"
                  >
                    {hop}
                  </Button>
                );
              })}
            </div>
          ) : (
            <p className="rounded-xl border border-neutral-900 bg-black px-3 py-2 text-xs text-neutral-500">
              Select a frame size first to pick a valid hop size.
            </p>
          )}
        </div>

        {/* Alpha (Custom NumberInput + Custom Slider) */}
        <div>
          <div className="mb-2 flex items-center justify-between gap-2 text-xs">
            <label
              htmlFor="param-alpha-number"
              className="font-medium text-neutral-400"
            >
              Alpha (Noise Smoothing)
            </label>
            <NumberInput
              id="param-alpha-number"
              ariaLabel="Alpha noise smoothing"
              min={0}
              max={1}
              step={0.01}
              decimals={2}
              disabled={isProcessing}
              value={params.alpha}
              onChange={(alpha) => onChange({ ...params, alpha })}
            />
          </div>
          <Slider
            id="param-alpha"
            ariaLabel="Alpha noise smoothing slider"
            min={0}
            max={1}
            step={0.01}
            decimals={2}
            disabled={isProcessing}
            value={params.alpha}
            onChange={(alpha) => onChange({ ...params, alpha })}
          />
          <div className="mt-1 flex justify-between font-mono text-[10px] text-neutral-600">
            <span>0.00</span>
            <span>1.00</span>
          </div>
        </div>

        {/* Spectral Floor (Custom NumberInput + Custom Slider) */}
        <div>
          <div className="mb-2 flex items-center justify-between gap-2 text-xs">
            <label
              htmlFor="param-spectral-floor-number"
              className="font-medium text-neutral-400"
            >
              Spectral Floor (Min Gain)
            </label>
            <NumberInput
              id="param-spectral-floor-number"
              ariaLabel="Spectral floor minimum gain"
              min={0}
              max={0.5}
              step={0.01}
              decimals={2}
              disabled={isProcessing}
              value={params.spectral_floor}
              onChange={(spectral_floor) =>
                onChange({ ...params, spectral_floor })
              }
            />
          </div>
          <Slider
            id="param-spectral-floor"
            ariaLabel="Spectral floor slider"
            min={0}
            max={0.5}
            step={0.01}
            decimals={2}
            disabled={isProcessing}
            value={params.spectral_floor}
            onChange={(spectral_floor) =>
              onChange({ ...params, spectral_floor })
            }
          />
          <div className="mt-1 flex justify-between font-mono text-[10px] text-neutral-600">
            <span>0.00</span>
            <span>0.50</span>
          </div>
        </div>

        {/* Enhance CTA (Custom Button with live status feedback) */}
        <div className="pt-1">
          <Button
            variant={
              !isProcessing && feedback?.type === "error"
                ? "danger"
                : "primary"
            }
            size="md"
            fullWidth
            loading={isProcessing}
            disabled={!canSubmit}
            onClick={onEnhance}
            className={
              !isProcessing && feedback?.type === "success"
                ? "border-emerald-500 bg-emerald-500 text-black hover:border-emerald-400 hover:bg-emerald-400"
                : ""
            }
          >
            {isProcessing ? (
              <span>Processing DSP Pipeline...</span>
            ) : feedback?.type === "error" ? (
              <>
                <HugeiconsIcon
                  icon={AlertCircleIcon}
                  size={16}
                  strokeWidth={1.75}
                  shapeRendering="geometricPrecision"
                />
                <span>{feedback.label}</span>
              </>
            ) : feedback?.type === "success" ? (
              <>
                <HugeiconsIcon
                  icon={CheckmarkCircle02Icon}
                  size={16}
                  strokeWidth={1.75}
                  shapeRendering="geometricPrecision"
                />
                <span>{feedback.label}</span>
              </>
            ) : (
              <>
                <HugeiconsIcon
                  icon={SparklesIcon}
                  size={16}
                  strokeWidth={1.75}
                  shapeRendering="geometricPrecision"
                />
                <span>Enhance Audio</span>
              </>
            )}
          </Button>

          {!isProcessing && feedback?.detail && (
            <p
              className={[
                "mt-2 text-center text-[11px]",
                feedback.type === "error"
                  ? "text-red-400"
                  : "text-emerald-400",
              ].join(" ")}
            >
              {feedback.detail}
            </p>
          )}

          {!isProcessing && !feedback && (!hasFile || !complete) && (
            <p className="mt-2 text-center text-[11px] text-neutral-500">
              {!hasFile
                ? "Upload a noisy .wav file to begin."
                : "Configure all 5 DSP parameters (or click Load Schema Defaults) to enhance."}
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
