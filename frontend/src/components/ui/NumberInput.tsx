"use client";

import { HugeiconsIcon } from "@hugeicons/react";
import { ArrowDown01Icon, ArrowUp01Icon } from "@hugeicons/core-free-icons";

export interface NumberInputProps {
  id?: string;
  value: number | undefined;
  onChange: (value: number | undefined) => void;
  min?: number;
  max?: number;
  step?: number;
  decimals?: number;
  placeholder?: string;
  disabled?: boolean;
  className?: string;
  ariaLabel?: string;
}

function clampAndRound(
  raw: number,
  min?: number,
  max?: number,
  decimals = 2,
): number {
  let v = raw;
  if (min !== undefined && v < min) v = min;
  if (max !== undefined && v > max) v = max;
  const factor = 10 ** decimals;
  return Math.round(v * factor) / factor;
}

export function NumberInput({
  id,
  value,
  onChange,
  min,
  max,
  step = 0.01,
  decimals = 2,
  placeholder = "—",
  disabled = false,
  className = "",
  ariaLabel,
}: NumberInputProps) {
  const stepBy = (direction: 1 | -1) => {
    if (disabled) return;
    const base = value ?? (min ?? 0);
    onChange(clampAndRound(base + direction * step, min, max, decimals));
  };

  const atMax = max !== undefined && value !== undefined && value >= max;
  const atMin = min !== undefined && value !== undefined && value <= min;

  return (
    <div
      className={[
        "inline-flex items-stretch overflow-hidden rounded-lg border border-neutral-800 bg-black transition focus-within:border-white",
        disabled ? "opacity-40" : "hover:border-neutral-700",
        className,
      ].join(" ")}
    >
      <input
        id={id}
        type="number"
        inputMode="decimal"
        autoComplete="off"
        data-form-type="other"
        suppressHydrationWarning
        min={min}
        max={max}
        step={step}
        disabled={disabled}
        aria-label={ariaLabel}
        placeholder={placeholder}
        value={value ?? ""}
        onChange={(e) => {
          const raw = e.target.value;
          if (raw === "") {
            onChange(undefined);
            return;
          }
          const parsed = Number(raw);
          if (!Number.isNaN(parsed)) {
            onChange(clampAndRound(parsed, min, max, decimals));
          }
        }}
        className="w-16 bg-transparent px-2.5 py-1 text-right font-mono text-xs text-white placeholder:text-neutral-600 focus:outline-none disabled:cursor-not-allowed"
      />

      <div className="flex flex-col border-l border-neutral-800 bg-neutral-950">
        <button
          type="button"
          tabIndex={-1}
          disabled={disabled || atMax}
          onClick={() => stepBy(1)}
          aria-label="Increment value"
          className="flex flex-1 cursor-pointer items-center justify-center px-1.5 text-neutral-400 transition hover:bg-neutral-800 hover:text-white disabled:cursor-not-allowed disabled:opacity-30"
        >
          <HugeiconsIcon
            icon={ArrowUp01Icon}
            size={11}
            strokeWidth={2}
            shapeRendering="geometricPrecision"
          />
        </button>
        <div className="h-px bg-neutral-800" />
        <button
          type="button"
          tabIndex={-1}
          disabled={disabled || atMin}
          onClick={() => stepBy(-1)}
          aria-label="Decrement value"
          className="flex flex-1 cursor-pointer items-center justify-center px-1.5 text-neutral-400 transition hover:bg-neutral-800 hover:text-white disabled:cursor-not-allowed disabled:opacity-30"
        >
          <HugeiconsIcon
            icon={ArrowDown01Icon}
            size={11}
            strokeWidth={2}
            shapeRendering="geometricPrecision"
          />
        </button>
      </div>
    </div>
  );
}
