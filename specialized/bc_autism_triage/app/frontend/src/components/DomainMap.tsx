import { DOMAIN_LABEL, LEVEL_LABEL } from "../labels";
import type { DifferentialItem, DomainScore } from "../types";

function levelColor(level: string): string {
  switch (level) {
    case "high":
      return "bg-brand-blue";
    case "mixed":
      return "bg-brand-sky";
    case "low":
      return "bg-slate-300";
    default:
      return "bg-slate-200";
  }
}

// Bar length encodes the qualitative evidence level, so equal labels render
// equal-length bars (rather than the raw authored score).
function levelWidth(level: string): number {
  switch (level) {
    case "high":
      return 90;
    case "mixed":
      return 55;
    case "low":
      return 28;
    default:
      return 12;
  }
}

export default function DomainMap({
  dsm5,
  differential,
  onCite,
}: {
  dsm5: DomainScore[];
  differential: DifferentialItem[];
  onCite: (id: string) => void;
}) {
  return (
    <div className="space-y-4">
      <div className="space-y-3">
        {dsm5.map((d) => (
          <div key={d.domain}>
            <div className="flex justify-between text-sm">
              <span className="text-ink">{DOMAIN_LABEL[d.domain] ?? d.domain}</span>
              <span className="text-muted">{LEVEL_LABEL[d.level]}</span>
            </div>
            <div className="mt-1 h-2 w-full rounded-full bg-canvas">
              <div
                className={`h-2 rounded-full ${levelColor(d.level)}`}
                style={{ width: `${levelWidth(d.level)}%` }}
              />
            </div>
          </div>
        ))}
      </div>

      {differential.length > 0 && (
        <div className="rounded-md border border-amber-200 bg-amber-50 p-3">
          <div className="text-xs font-semibold uppercase tracking-wide text-signal-consider">
            Consider differential
          </div>
          <ul className="mt-2 space-y-1.5 text-sm">
            {differential.map((d) => (
              <li key={d.label} className="flex items-center justify-between gap-2">
                <span className="text-ink">
                  {d.label}
                  <span className="text-muted"> — {d.strength}</span>
                </span>
                <span className="flex gap-1">
                  {(d.citations ?? []).map((c) => (
                    <button
                      key={c}
                      onClick={() => onCite(c)}
                      className="rounded border border-amber-300 bg-white px-1.5 text-xs text-signal-consider hover:bg-amber-100"
                    >
                      {c}
                    </button>
                  ))}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
