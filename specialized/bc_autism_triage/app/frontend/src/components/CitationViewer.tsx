import type { Citation, ChartDocument } from "../types";

function highlight(text: string, snippet: string) {
  const idx = text.indexOf(snippet);
  if (idx < 0) return <>{text}</>;
  return (
    <>
      {text.slice(0, idx)}
      <mark>{text.slice(idx, idx + snippet.length)}</mark>
      {text.slice(idx + snippet.length)}
    </>
  );
}

export default function CitationViewer({
  activeCitation,
  citations,
  documents,
}: {
  activeCitation: string | null;
  citations: Citation[];
  documents: ChartDocument[];
}) {
  const cite = citations.find((c) => c.id === activeCitation) ?? null;
  const doc = cite ? documents.find((d) => d.id === cite.doc) ?? null : null;
  const page = doc && cite ? doc.pages.find((p) => p.page === cite.page) ?? null : null;

  return (
    <div className="rounded-lg border border-line bg-surface shadow-card">
      <div className="border-b border-line px-4 py-2.5">
        <div className="text-xs font-semibold uppercase tracking-wide text-muted">Source document</div>
        {cite && doc ? (
          <div className="mt-0.5 text-sm font-medium text-brand-navy">
            {doc.title} · {doc.year} · page {cite.page}
          </div>
        ) : (
          <div className="mt-0.5 text-sm text-muted">Select a citation to view its source.</div>
        )}
      </div>

      <div className="p-4">
        {page ? (
          <>
            <div className="rounded-md border border-line bg-canvas p-4 text-sm leading-relaxed text-ink">
              {highlight(page.text, cite!.snippet)}
            </div>
            <div className="mt-3 flex items-center justify-between text-xs text-muted">
              <span>{doc!.type}</span>
              <span>Page {cite!.page} of {doc!.pages.length}</span>
            </div>
          </>
        ) : (
          <div className="flex h-48 items-center justify-center rounded-md border border-dashed border-line text-sm text-muted">
            Click any [citation] in the brief to open the exact source passage here.
          </div>
        )}
      </div>
    </div>
  );
}
