import { useState } from "react";
import Inbox from "./components/Inbox";
import CaseBrief from "./components/CaseBrief";
import Decisions from "./components/Decisions";

type View = "queue" | "decisions";

export default function App() {
  const [view, setView] = useState<View>("queue");
  const [openCaseId, setOpenCaseId] = useState<string | null>(null);

  function go(v: View) {
    setOpenCaseId(null);
    setView(v);
  }

  const navClass = (active: boolean) =>
    `rounded-md px-3 py-1.5 text-sm font-medium ${
      active ? "bg-white/15 text-white" : "text-white/70 hover:text-white"
    }`;

  return (
    <div className="h-full flex flex-col">
      <header className="shrink-0 bg-brand-navy text-white">
        <div className="mx-auto max-w-[1500px] px-6 py-3 flex items-center gap-4">
          <div className="flex items-center gap-3">
            <div className="h-8 w-8 rounded bg-brand-sky flex items-center justify-center font-bold text-brand-navy">
              T
            </div>
            <div className="leading-tight">
              <div className="font-bold tracking-tight">Triage Copilot</div>
              <div className="text-xs text-white/70">BC Autism Assessment Network — Sunny Hill</div>
            </div>
          </div>
          <nav className="ml-6 flex items-center gap-1">
            <button className={navClass(view === "queue")} onClick={() => go("queue")}>
              Triage queue
            </button>
            <button className={navClass(view === "decisions")} onClick={() => go("decisions")}>
              Decisions
            </button>
          </nav>
          <div className="ml-auto flex items-center gap-3 text-xs">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-300" />
              De-identified
            </span>
            <span className="text-white/70">Synthetic data — demonstration</span>
          </div>
        </div>
      </header>

      <main className="min-h-0 flex-1 overflow-hidden">
        {openCaseId ? (
          <CaseBrief caseId={openCaseId} onBack={() => setOpenCaseId(null)} />
        ) : (
          <div className="h-full overflow-y-auto">
            <div className="mx-auto w-full max-w-[1500px] px-6 py-6">
              {view === "decisions" ? (
                <Decisions onOpen={setOpenCaseId} />
              ) : (
                <Inbox onOpen={setOpenCaseId} />
              )}
            </div>
          </div>
        )}
      </main>

      <footer className="shrink-0 border-t border-line bg-surface">
        <div className="mx-auto max-w-[1500px] px-6 py-2.5 text-xs text-muted">
          The assistant surfaces and cites evidence from the record. A clinician decides the
          pathway. It does not diagnose.
        </div>
      </footer>
    </div>
  );
}
