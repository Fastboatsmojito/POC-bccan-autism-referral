import type { CaseDetail, CaseRow, ChatResponse, Decision } from "./types";

async function getJSON<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}

async function postJSON<T>(url: string, body: unknown): Promise<T> {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}

export const api = {
  listCases: () => getJSON<{ cases: CaseRow[] }>("/api/cases").then((d) => d.cases),
  getCase: (id: string) => getJSON<CaseDetail>(`/api/cases/${id}`),
  chat: (id: string, question: string) =>
    postJSON<ChatResponse>(`/api/cases/${id}/chat`, { question }),
  decide: (id: string, pathway: string, rationale: string) =>
    postJSON<Record<string, unknown>>(`/api/cases/${id}/decision`, {
      pathway,
      rationale,
    }),
  listDecisions: (caseId?: string) =>
    getJSON<{ decisions: Decision[] }>(
      caseId ? `/api/decisions?case_id=${caseId}` : "/api/decisions"
    ).then((d) => d.decisions),
  caseDecisions: (id: string) =>
    getJSON<{ decisions: Decision[] }>(`/api/cases/${id}/decisions`).then((d) => d.decisions),
};
