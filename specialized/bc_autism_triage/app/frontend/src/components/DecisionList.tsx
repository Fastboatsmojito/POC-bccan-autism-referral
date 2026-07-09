import { useEffect, useRef, useState } from "react";
import { PATHWAY_LABEL, formatRelative, formatTime } from "../labels";
import type { Decision } from "../types";
import { IconChevron } from "./icons";

export default function DecisionList({
  decisions,
  showName = true,
}: {
  decisions: Decision[];
  showName?: boolean;
}) {
  // decisions arrive newest-first. Identify each by its timestamp so open/closed
  // state stays attached to the right entry even after a new decision is logged.
  const idOf = (d: Decision) => d.decided_utc;
  const newestId = decisions[0] ? idOf(decisions[0]) : null;

  const [openId, setOpenId] = useState<string | null>(newestId);
  const prevNewest = useRef<string | null>(newestId);

  // When a new decision is logged (newest changes), open it as the current disposition.
  useEffect(() => {
    if (newestId && newestId !== prevNewest.current) {
      setOpenId(newestId);
      prevNewest.current = newestId;
    }
  }, [newestId]);

  if (decisions.length === 0) {
    return (
      <div className="rounded-md border border-dashed border-line px-4 py-6 text-center text-sm text-muted">
        No decisions logged yet.
      </div>
    );
  }

  return (
    <div className="max-h-[24rem] space-y-2 overflow-y-auto pr-1">
      {decisions.map((d, i) => {
        const id = idOf(d);
        const isOpen = openId === id;
        const isCurrent = i === 0;
        const older = decisions[i + 1];
        const changedFrom =
          older && older.pathway !== d.pathway
            ? PATHWAY_LABEL[older.pathway] ?? older.pathway
            : null;
        const rationale = d.rationale?.trim() ?? "";

        return (
          <div
            key={id + i}
            className={`overflow-hidden rounded-md border ${
              isCurrent ? "border-brand-blue/50 bg-blue-50/30" : "border-line bg-surface"
            }`}
          >
            <button
              type="button"
              onClick={() => setOpenId(isOpen ? null : id)}
              aria-expanded={isOpen}
              className="flex w-full items-center gap-3 px-3 py-2 text-left hover:bg-canvas/60"
            >
              <IconChevron
                width={16}
                height={16}
                className={`shrink-0 text-muted transition-transform ${isOpen ? "" : "-rotate-90"}`}
              />
              {/* Fixed-width pathway column so everything after it lines up */}
              <span className="w-44 shrink-0">
                <span className="inline-flex max-w-full items-center truncate rounded-full border border-blue-200 bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-signal-likely">
                  {PATHWAY_LABEL[d.pathway] ?? d.pathway}
                </span>
              </span>
              {showName && (
                <span className="w-28 shrink-0 truncate text-sm font-semibold text-ink">
                  {d.pseudonym}
                </span>
              )}
              <span className="min-w-0 flex-1 truncate text-xs text-muted">
                {rationale || <span className="text-line">No rationale</span>}
              </span>
              {/* Fixed status column, right-aligned */}
              <span className="flex w-28 shrink-0 items-center justify-end gap-1">
                {changedFrom && (
                  <span
                    title={`Changed from ${changedFrom}`}
                    className="inline-flex items-center rounded-full bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-signal-consider"
                  >
                    Changed
                  </span>
                )}
                {isCurrent && (
                  <span className="rounded-full bg-brand-navy px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide text-white">
                    Current
                  </span>
                )}
              </span>
              <span
                className="w-16 shrink-0 text-right text-xs text-muted"
                title={formatTime(d.decided_utc)}
              >
                {formatRelative(d.decided_utc)}
              </span>
            </button>

            {isOpen && (
              <div className="border-t border-line px-3 py-2.5">
                <div className="mb-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted">
                  <span>{formatTime(d.decided_utc)}</span>
                  <span aria-hidden>·</span>
                  <span>{d.decided_by}</span>
                  <span className="rounded-full bg-canvas px-2 py-0.5">
                    {d.persisted ?? "memory"}
                  </span>
                  {changedFrom && (
                    <span className="text-signal-consider">
                      Changed from {changedFrom}
                    </span>
                  )}
                </div>
                {rationale ? (
                  <div className="max-h-40 overflow-y-auto whitespace-pre-wrap break-words rounded-md border border-line bg-canvas p-3 text-sm text-ink">
                    {rationale}
                  </div>
                ) : (
                  <p className="text-sm italic text-line">No rationale provided.</p>
                )}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
