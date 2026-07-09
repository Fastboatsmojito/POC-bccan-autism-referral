import { useEffect, useMemo, useState } from "react";
import { api } from "../api";
import type { CaseRow, Decision } from "../types";
import DecisionList from "./DecisionList";

export default function Decisions({ onOpen }: { onOpen: (id: string) => void }) {
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [cases, setCases] = useState<CaseRow[]>([]);
  const [filter, setFilter] = useState<string>("all");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.listCases().then(setCases).catch(() => undefined);
  }, []);

  useEffect(() => {
    setError(null);
    api
      .listDecisions(filter === "all" ? undefined : filter)
      .then(setDecisions)
      .catch((e) => setError(String(e)));
  }, [filter]);

  const nameOptions = useMemo(
    () => cases.map((c) => ({ id: c.id, label: c.pseudonym })),
    [cases]
  );

  return (
    <section>
      <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-brand-navy">Logged decisions</h1>
          <p className="text-sm text-muted">
            Append-only triage decision log. Clinician-made; the assistant does not decide.
          </p>
        </div>
        <div className="flex items-center gap-2 text-sm">
          <label className="text-muted">Filter by name</label>
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="rounded-md border border-line px-3 py-1.5 text-sm outline-none focus:border-brand-blue"
          >
            <option value="all">All records</option>
            {nameOptions.map((o) => (
              <option key={o.id} value={o.id}>
                {o.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {error && (
        <div className="mb-3 rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-signal-consider">
          {error}
        </div>
      )}

      <div className="rounded-lg border border-line bg-surface p-4 shadow-card">
        <DecisionList decisions={decisions} />
      </div>

      {decisions.length > 0 && (
        <p className="mt-3 text-xs text-muted">
          Tip: open a record from the{" "}
          <button onClick={() => onOpen(decisions[0].case_id)} className="text-brand-blue hover:underline">
            triage brief
          </button>{" "}
          to see its decisions alongside the evidence.
        </p>
      )}
    </section>
  );
}
