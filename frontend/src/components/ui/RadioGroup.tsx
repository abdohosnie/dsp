"use client";

export interface RadioOption<T extends string> {
  value: T;
  label: string;
  description?: string;
}

export interface RadioGroupProps<T extends string> {
  name: string;
  value: T | undefined;
  onChange: (value: T) => void;
  options: Array<RadioOption<T>>;
  disabled?: boolean;
  columns?: 1 | 2;
}

export function RadioGroup<T extends string>({
  name,
  value,
  onChange,
  options,
  disabled = false,
  columns = 2,
}: RadioGroupProps<T>) {
  return (
    <div
      role="radiogroup"
      aria-label={name}
      className={[
        "grid gap-2",
        columns === 2 ? "grid-cols-1 sm:grid-cols-2" : "grid-cols-1",
      ].join(" ")}
    >
      {options.map((option) => {
        const selected = value === option.value;
        return (
          <button
            key={option.value}
            type="button"
            role="radio"
            aria-checked={selected}
            disabled={disabled}
            onClick={() => onChange(option.value)}
            className={[
              "flex cursor-pointer items-start gap-2.5 rounded-xl border px-3.5 py-2.5 text-left transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/40 disabled:cursor-not-allowed disabled:opacity-40",
              selected
                ? "border-white bg-white text-black"
                : "border-neutral-800 bg-black text-neutral-200 hover:border-neutral-600",
            ].join(" ")}
          >
            {/* Custom Radio Indicator */}
            <span
              aria-hidden="true"
              className={[
                "mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full border transition",
                selected
                  ? "border-black bg-black"
                  : "border-neutral-600 bg-transparent",
              ].join(" ")}
            >
              <span
                className={[
                  "h-1.5 w-1.5 rounded-full transition",
                  selected ? "scale-100 bg-white" : "scale-0 bg-transparent",
                ].join(" ")}
              />
            </span>

            <span className="flex min-w-0 flex-col">
              <span className="text-xs font-semibold">{option.label}</span>
              {option.description && (
                <span
                  className={[
                    "mt-0.5 text-[11px]",
                    selected ? "text-neutral-700" : "text-neutral-500",
                  ].join(" ")}
                >
                  {option.description}
                </span>
              )}
            </span>
          </button>
        );
      })}
    </div>
  );
}
