export type Signal = "autism_likely" | "consider_differential" | "needs_info";

export interface CaseRow {
  id: string;
  pseudonym: string;
  age: number;
  health_authority: string;
  signal: Signal;
  document_count: number;
  gap_count: number;
}

export interface KeyPoint {
  n: number;
  kind: "finding" | "gap";
  text: string;
  citations: string[];
}

export interface TimelineEntry {
  year: number;
  label: string;
  note: string;
  doc: string;
}

export interface DomainScore {
  domain: string;
  level: "low" | "mixed" | "high" | "untested";
  score: number;
}

export interface DifferentialItem {
  label: string;
  strength: string;
  citations?: string[];
}

export interface Citation {
  id: string;
  doc: string;
  page: number;
  label: string;
  snippet: string;
}

export interface DocPage {
  page: number;
  text: string;
}

export interface ChartDocument {
  id: string;
  title: string;
  type: string;
  year: number;
  pages: DocPage[];
}

export interface CaseDetail {
  id: string;
  pseudonym: string;
  age: number;
  health_authority: string;
  referrer_role?: string;
  signal: Signal;
  documents: ChartDocument[];
  brief: {
    key_points: KeyPoint[];
    timeline: TimelineEntry[];
    dsm5: DomainScore[];
    differential: DifferentialItem[];
    expert_note?: string;
  };
  citations: Citation[];
  deid_removed_counts: Record<string, number>;
  unresolved_citations: string[];
}

export interface ChatResponse {
  answer: string;
  sources: string[];
  mode: string;
}

export interface Decision {
  case_id: string;
  pseudonym: string;
  pathway: string;
  rationale: string;
  decided_by: string;
  decided_utc: string;
  persisted?: string;
}
