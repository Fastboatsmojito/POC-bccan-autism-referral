import { useEffect, useMemo, useRef, useState } from "react";
import { api } from "../api";
import { IconChevron, IconClose, IconMessage, IconShield } from "./icons";

interface Exchange {
  id: string;
  question: string;
  answer: string;
  sources: string[];
}

export interface PatientContext {
  pseudonym: string;
  age: number;
  health_authority: string;
}

export default function CopilotPanel({
  caseId,
  patient,
  open,
  onOpenChange,
  onCite,
}: {
  caseId: string;
  patient: PatientContext;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onCite: (id: string) => void;
}) {
  const [exchanges, setExchanges] = useState<Exchange[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [showJump, setShowJump] = useState(false);

  const bottomRef = useRef<HTMLDivElement | null>(null);
  const itemRefs = useRef<Record<string, HTMLDivElement | null>>({});

  // Reset the thread when the patient changes.
  useEffect(() => {
    setExchanges([]);
    setInput("");
    setShowJump(false);
  }, [caseId]);

  useEffect(() => {
    if (open) bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [exchanges, open]);

  const recent = useMemo(() => exchanges.slice().reverse(), [exchanges]);

  async function send() {
    const q = input.trim();
    if (!q || busy) return;
    setInput("");
    setBusy(true);
    try {
      const res = await api.chat(caseId, q);
      const id = `${Date.now()}`;
      setExchanges((prev) => [...prev, { id, question: q, answer: res.answer, sources: res.sources }]);
    } catch (e) {
      const id = `${Date.now()}`;
      setExchanges((prev) => [
        ...prev,
        { id, question: q, answer: `Unable to answer: ${String(e)}`, sources: [] },
      ]);
    } finally {
      setBusy(false);
    }
  }

  function jumpTo(id: string) {
    setShowJump(false);
    itemRefs.current[id]?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  // Collapsed — floating launcher pill, bottom-right, above the content
  if (!open) {
    const idle = exchanges.length === 0;
    return (
      <div className="pointer-events-none fixed bottom-6 right-6 z-30">
        <button
          type="button"
          onClick={() => onOpenChange(true)}
          title="Open the Chart Assistant"
          className="pointer-events-auto group relative inline-flex items-center gap-2.5 rounded-full bg-brand-blue py-3 pl-3 pr-5 text-white shadow-[0_8px_24px_rgba(16,42,67,0.28)] transition hover:bg-brand-navy"
        >
          {idle && (
            <span className="absolute inset-0 -z-10 animate-ping rounded-full bg-brand-blue/40" />
          )}
          <span className="flex h-8 w-8 items-center justify-center rounded-full bg-white/15">
            <IconMessage width={18} height={18} />
          </span>
          <span className="text-sm font-semibold">Chart Assistant</span>
          {!idle && (
            <span className="ml-0.5 rounded-full bg-white px-1.5 text-[11px] font-bold text-brand-blue">
              {exchanges.length}
            </span>
          )}
        </button>
      </div>
    );
  }

  return (
    <aside className="flex h-full w-[400px] shrink-0 flex-col border-l border-line bg-surface">
      {/* Header — patient aware */}
      <div className="border-b border-line px-4 py-3">
        <div className="flex items-center gap-2">
          <IconMessage width={18} height={18} className="text-brand-blue" />
          <div className="text-sm font-semibold text-brand-navy">Chart Assistant</div>
          <button
            type="button"
            onClick={() => onOpenChange(false)}
            aria-label="Collapse"
            className="ml-auto rounded-md p-1 text-muted hover:bg-canvas hover:text-ink"
          >
            <IconClose width={16} height={16} />
          </button>
        </div>
        <div className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted">
          <span className="font-medium text-ink">{patient.pseudonym}</span>
          <span>· {patient.age} yrs</span>
          <span>· {patient.health_authority}</span>
          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-1.5 py-0.5 text-brand-teal">
            <IconShield width={11} height={11} />
            De-identified
          </span>
        </div>
      </div>

      {/* Recent questions — collapsible jump-list */}
      {exchanges.length > 0 && (
        <div className="border-b border-line">
          <button
            type="button"
            onClick={() => setShowJump((v) => !v)}
            className="flex w-full items-center gap-2 px-4 py-2 text-xs font-medium text-brand-navy hover:bg-canvas"
          >
            <IconChevron
              width={14}
              height={14}
              className={`transition-transform ${showJump ? "" : "-rotate-90"}`}
            />
            Recent questions ({exchanges.length})
          </button>
          {showJump && (
            <ul className="max-h-40 overflow-y-auto px-2 pb-2">
              {recent.map((e) => (
                <li key={e.id}>
                  <button
                    type="button"
                    onClick={() => jumpTo(e.id)}
                    className="flex w-full items-start gap-2 rounded-md px-2.5 py-1.5 text-left text-xs text-ink hover:bg-canvas"
                  >
                    <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-line" />
                    <span className="line-clamp-2">{e.question}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {/* Conversation thread */}
      <div className="flex-1 space-y-4 overflow-y-auto px-4 py-4">
        {exchanges.length === 0 && !busy && (
          <div className="rounded-md border border-dashed border-line p-4 text-sm text-muted">
            Ask about this record — grounded in the chart, every answer cites its sources.
            <div className="mt-2 text-xs">e.g. “Was autism ever raised before, and by whom?”</div>
          </div>
        )}
        {exchanges.map((e) => (
          <div
            key={e.id}
            ref={(el) => (itemRefs.current[e.id] = el)}
            className="space-y-2 scroll-mt-2"
          >
            <div className="text-right">
              <span className="inline-block rounded-lg bg-brand-blue px-3 py-2 text-sm text-white">
                {e.question}
              </span>
            </div>
            <div>
              <div className="inline-block rounded-lg bg-canvas px-3 py-2 text-sm text-ink">
                {e.answer}
              </div>
              {e.sources.length > 0 && (
                <div className="mt-1 flex flex-wrap gap-1">
                  {e.sources.map((s) => (
                    <button
                      key={s}
                      onClick={() => onCite(s)}
                      className="rounded border border-line bg-white px-1.5 text-xs text-brand-blue hover:bg-blue-50"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {busy && <div className="text-sm text-muted">Reviewing the record…</div>}
        <div ref={bottomRef} />
      </div>

      {/* Composer */}
      <div className="border-t border-line p-3">
        <div className="flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && send()}
            placeholder="Ask about this record…"
            className="flex-1 rounded-md border border-line px-3 py-2 text-sm outline-none focus:border-brand-blue"
          />
          <button
            onClick={send}
            disabled={busy}
            className="rounded-md bg-brand-blue px-4 py-2 text-sm font-medium text-white hover:bg-brand-navy disabled:opacity-50"
          >
            Send
          </button>
        </div>
      </div>
    </aside>
  );
}
