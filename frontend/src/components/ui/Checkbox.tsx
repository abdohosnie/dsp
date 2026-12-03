"use client";

import { HugeiconsIcon } from "@hugeicons/react";
import { Tick02Icon } from "@hugeicons/core-free-icons";

export interface CheckboxProps {
  id?: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  label?: string;
  description?: string;
  disabled?: boolean;
}

export function Checkbox({
  id,
  checked,
  onChange,
  label,
  description,
  disabled = false,
}: CheckboxProps) {
  return (
    <label
      htmlFor={id}
      className={[
        "inline-flex items-start gap-2.5 select-none",
        disabled ? "cursor-not-allowed opacity-40" : "cursor-pointer",
      ].join(" ")}
    >
      <button
        id={id}
        type="button"
        role="checkbox"
        aria-checked={checked}
        disabled={disabled}
        onClick={() => onChange(!checked)}
        className={[
          "mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-[5px] border transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/40",
          checked
            ? "border-white bg-white text-black"
            : "border-neutral-700 bg-black text-transparent hover:border-neutral-500",
        ].join(" ")}
      >
        {checked && (
          <HugeiconsIcon
            icon={Tick02Icon}
            size={12}
            strokeWidth={2.5}
            shapeRendering="geometricPrecision"
          />
        )}
      </button>

      {(label || description) && (
        <span className="flex flex-col">
          {label && <span className="text-xs font-medium text-neutral-200">{label}</span>}
          {description && (
            <span className="text-[11px] text-neutral-500">{description}</span>
          )}
        </span>
      )}
    </label>
  );
}
