import type { TimelineEntry } from "../types";

export default function Timeline({ items }: { items: TimelineEntry[] }) {
  return (
    <div className="relative pl-1">
      <div className="absolute left-[7px] top-2 bottom-2 w-px bg-line" />
      <ol className="space-y-3">
        {items.map((it, i) => (
          <li key={i} className="relative pl-6">
            <span className="absolute left-0 top-1.5 h-3.5 w-3.5 rounded-full border-2 border-brand-blue bg-surface" />
            <div className="flex items-baseline gap-2">
              <span className="text-sm font-semibold text-brand-navy">{it.year}</span>
              <span className="text-sm font-medium text-ink">{it.label}</span>
            </div>
            <div className="text-sm text-muted">{it.note}</div>
          </li>
        ))}
      </ol>
    </div>
  );
}
