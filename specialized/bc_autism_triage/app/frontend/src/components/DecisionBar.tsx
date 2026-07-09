import { useState } from "react";
import { api } from "../api";
import { PATHWAYS } from "../labels";

export default function DecisionBar({
  caseId,
  onLogged,
}: {
  caseId: string;
  onLogged?: () => void;
}) {
  const [pathway, setPathway] = useState<string>(PATHWAYS[0].id);
  const [rationale, setRationale] = useState("");
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  async function submit() {
    setBusy(true);
    try {
      await api.decide(caseId, pathway, rationale);
      setRationale("");
      setSaved(true);
      onLogged?.();
      setTimeout(() => setSaved(false), 4000);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="rounded-lg border border-line bg-surface shadow-card">
      <div className="border-b border-line px-4 py-2.5">
        <div className="text-sm font-semibold text-brand-navy">Clinician decision</div>
        <div className="text-xs text-muted">The pathway is decided by the clinician, not the assistant.</div>
      </div>
      <div className="p-4 space-y-3">
        <div className="flex flex-wrap gap-2">
          {PATHWAYS.map((p) => (
            <label
              key={p.id}
              className={`cursor-pointer rounded-md border px-3 py-1.5 text-sm ${
                pathway === p.id
                  ? "border-brand-blue bg-blue-50 text-brand-navy font-medium"
                  : "border-line text-muted hover:border-brand-sky"
              }`}
            >
              <input
                type="radio"
                name="pathway"
                value={p.id}
                checked={pathway === p.id}
                onChange={() => setPathway(p.id)}
                className="sr-only"
              />
              {p.label}
            </label>
          ))}
        </div>
        <textarea
          value={rationale}
          onChange={(e) => setRationale(e.target.value)}
          placeholder="Rationale (optional)…"
          rows={2}
          className="w-full rounded-md border border-line px-3 py-2 text-sm outline-none focus:border-brand-blue"
        />
        <div className="flex items-center gap-3">
          <button
            onClick={submit}
            disabled={busy}
            className="rounded-md bg-brand-navy px-4 py-2 text-sm font-medium text-white hover:bg-brand-blue disabled:opacity-50"
          >
            Log decision
          </button>
          {saved && <span className="text-sm text-brand-teal">Decision logged.</span>}
        </div>
      </div>
    </div>
  );
}
