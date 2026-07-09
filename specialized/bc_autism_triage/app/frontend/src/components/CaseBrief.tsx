import { useCallback, useEffect, useState, type ReactNode } from "react";
import { api } from "../api";
import { PATHWAY_LABEL, SIGNAL_META } from "../labels";
import type { CaseDetail, Decision } from "../types";
import Timeline from "./Timeline";
import DomainMap from "./DomainMap";
import CitationViewer from "./CitationViewer";
import CopilotPanel from "./CopilotPanel";
import DecisionBar from "./DecisionBar";
import DecisionList from "./DecisionList";
import { IconArrow, IconClock, IconDocuments, IconShield, IconUsers } from "./icons";

function Card({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex h-full flex-col rounded-lg border border-line bg-surface shadow-card">
      <div className="border-b border-line px-4 py-2.5 text-sm font-semibold text-brand-navy">
        {title}
      </div>
      <div className="flex-1 p-4">{children}</div>
    </section>
  );
}

export default function CaseBrief({
  caseId,
  onBack,
}: {
  caseId: string;
  onBack: () => void;
}) {
  const [data, setData] = useState<CaseDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeCitation, setActiveCitation] = useState<string | null>(null);
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [copilotOpen, setCopilotOpen] = useState(false);

  const openCitation = useCallback((id: string) => {
    setActiveCitation(id);
  }, []);

  const loadDecisions = useCallback(() => {
    api.caseDecisions(caseId).then(setDecisions).catch(() => undefined);
  }, [caseId]);

  useEffect(() => {
    setData(null);
    setActiveCitation(null);
    api.getCase(caseId).then(setData).catch((e) => setError(String(e)));
    loadDecisions();
  }, [caseId, loadDecisions]);

  if (error) return <div className="text-sm text-signal-consider">{error}</div>;
  if (!data) return <div className="text-sm text-muted">Loading brief…</div>;

  const meta = SIGNAL_META[data.signal];
  const deidTotal = Object.values(data.deid_removed_counts).reduce((a, b) => a + b, 0);
  const years = data.brief.timeline.map((t) => t.year);
  const span = years.length ? `${Math.min(...years)}–${Math.max(...years)}` : "—";

  const initials = data.pseudonym
    .replace(/[^A-Za-z ]/g, "")
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((s) => s[0])
    .join("");

  return (
    <div className="flex h-full">
      <div className="min-w-0 flex-1 overflow-y-auto">
        <div className="mx-auto w-full max-w-[1500px] space-y-4 px-6 py-4">
      {/* Compact header band */}
      <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-card">
        <div className="flex flex-wrap items-center gap-3 bg-gradient-to-r from-brand-navy to-brand-blue px-4 py-3 text-white">
          <button
            onClick={onBack}
            className="inline-flex items-center gap-1 rounded-md bg-white/10 px-2 py-1 text-xs text-white/90 hover:bg-white/20"
          >
            <IconArrow width={14} height={14} className="rotate-180" />
            Queue
          </button>
          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-white/15 text-sm font-semibold">
            {initials}
          </div>
          <div>
            <h1 className="text-base font-bold leading-tight">{data.pseudonym}</h1>
            <div className="text-xs text-white/80">
              {data.age} years · {data.health_authority}
            </div>
          </div>
          <span className="ml-1 inline-flex items-center gap-2 rounded-full bg-white px-2.5 py-1 text-xs font-semibold text-brand-navy shadow-sm">
            <span className={`h-2 w-2 rounded-full ${meta.dot}`} />
            {meta.label}
          </span>
          {decisions[0] && (
            <span
              className="inline-flex items-center gap-1.5 rounded-full bg-white px-2.5 py-1 text-xs font-medium text-brand-navy"
              title={`Logged ${decisions[0].decided_by}`}
            >
              <span className="text-muted">Current:</span>
              {PATHWAY_LABEL[decisions[0].pathway] ?? decisions[0].pathway}
            </span>
          )}
          <div className="ml-auto flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-white/85">
            <span className="inline-flex items-center gap-1.5">
              <IconDocuments width={14} height={14} />
              {data.documents.length} documents
            </span>
            <span className="inline-flex items-center gap-1.5">
              <IconClock width={14} height={14} />
              Spans {span}
            </span>
            <span className="inline-flex items-center gap-1.5">
              <IconUsers width={14} height={14} />
              {data.referrer_role}
            </span>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-2.5 py-1">
              <IconShield width={13} height={13} />
              De-identified{deidTotal > 0 ? ` · ${deidTotal}` : ""}
            </span>
          </div>
        </div>
      </div>

      {/* Aligned 2-column grid: each row's left & right cards share the same height */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {/* Row 1 — What stands out | Source document */}
        <Card title="What stands out">
          <ol className="space-y-2.5">
            {data.brief.key_points.map((kp) => (
              <li key={kp.n} className="flex gap-3 text-sm">
                <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-brand-navy text-xs font-semibold text-white">
                  {kp.n}
                </span>
                <span className="text-ink">
                  {kp.kind === "gap" && (
                    <span className="mr-1.5 rounded bg-amber-100 px-1.5 py-0.5 text-xs font-medium text-signal-consider">
                      gap
                    </span>
                  )}
                  {kp.text}{" "}
                  {kp.citations.map((c) => (
                    <button
                      key={c}
                      onClick={() => setActiveCitation(c)}
                      className={`ml-0.5 rounded border px-1.5 text-xs ${
                        activeCitation === c
                          ? "border-brand-blue bg-brand-blue text-white"
                          : "border-line bg-canvas text-brand-blue hover:bg-blue-50"
                      }`}
                    >
                      {c}
                    </button>
                  ))}
                </span>
              </li>
            ))}
          </ol>
        </Card>

        <CitationViewer
          activeCitation={activeCitation}
          citations={data.citations}
          documents={data.documents}
        />

        {/* Row 2 — Developmental trajectory | DSM-5 domain map */}
        <Card title="Developmental trajectory">
          <Timeline items={data.brief.timeline} />
        </Card>

        <Card title="DSM-5 domain map & differential">
          <DomainMap
            dsm5={data.brief.dsm5}
            differential={data.brief.differential}
            onCite={setActiveCitation}
          />
          {data.brief.expert_note && (
            <div className="mt-4 rounded-md border border-line bg-canvas p-3 text-sm text-ink">
              <span className="font-semibold text-brand-navy">Expert note. </span>
              {data.brief.expert_note}
            </div>
          )}
        </Card>

        {/* Row 3 — Clinician decision | Logged decisions */}
        <DecisionBar caseId={caseId} onLogged={loadDecisions} />

        <Card title={`Logged decisions for ${data.pseudonym}`}>
          <DecisionList decisions={decisions} showName={false} />
        </Card>
      </div>
        </div>
      </div>

      {/* Docked, patient-aware AI copilot */}
      <CopilotPanel
        caseId={caseId}
        patient={{
          pseudonym: data.pseudonym,
          age: data.age,
          health_authority: data.health_authority,
        }}
        open={copilotOpen}
        onOpenChange={setCopilotOpen}
        onCite={openCitation}
      />
    </div>
  );
}
