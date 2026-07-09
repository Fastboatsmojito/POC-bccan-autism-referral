import { useEffect, useMemo, useState, type ReactNode } from "react";
import { api } from "../api";
import { SIGNAL_META } from "../labels";
import type { CaseRow, Signal } from "../types";
import {
  IconAlert,
  IconArrow,
  IconClose,
  IconDocuments,
  IconSearch,
  IconTarget,
  IconUsers,
} from "./icons";

type FilterKey = "all" | "autism_likely" | "consider_differential" | "gaps";

function initials(name: string): string {
  return name
    .replace(/[^a-zA-Z ]/g, "")
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((s) => s[0]?.toUpperCase())
    .join("");
}

function StatCard({
  label,
  value,
  accent,
  icon,
  active,
  onClick,
}: {
  label: string;
  value: number;
  accent: string;
  icon: ReactNode;
  active: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={`flex items-center gap-3 rounded-lg border bg-surface px-4 py-3 text-left shadow-card transition ${
        active
          ? "border-brand-blue ring-1 ring-brand-blue"
          : "border-line hover:border-brand-blue/50 hover:shadow-md"
      }`}
    >
      <div className={`flex h-10 w-10 items-center justify-center rounded-md ${accent}`}>
        {icon}
      </div>
      <div className="leading-tight">
        <div className="text-2xl font-bold text-brand-navy">{value}</div>
        <div className="text-xs text-muted">{label}</div>
      </div>
    </button>
  );
}

function EvidenceBar({ signal }: { signal: Signal }) {
  const level = signal === "autism_likely" ? 3 : signal === "consider_differential" ? 2 : 1;
  const color =
    signal === "autism_likely"
      ? "bg-signal-likely"
      : signal === "consider_differential"
        ? "bg-signal-consider"
        : "bg-signal-info";
  return (
    <div className="flex items-center gap-1" title="Evidence strength">
      {[1, 2, 3].map((n) => (
        <span
          key={n}
          className={`h-1.5 w-6 rounded-full ${n <= level ? color : "bg-line"}`}
        />
      ))}
    </div>
  );
}

export default function Inbox({ onOpen }: { onOpen: (id: string) => void }) {
  const [cases, setCases] = useState<CaseRow[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<FilterKey>("all");
  const [query, setQuery] = useState("");

  useEffect(() => {
    api.listCases().then(setCases).catch((e) => setError(String(e)));
  }, []);

  const stats = useMemo(() => {
    const by = (s: Signal) => cases.filter((c) => c.signal === s).length;
    return {
      total: cases.length,
      likely: by("autism_likely"),
      consider: by("consider_differential"),
      info: by("needs_info"),
      gaps: cases.reduce((a, c) => a + c.gap_count, 0),
      gapKids: cases.filter((c) => c.gap_count > 0).length,
    };
  }, [cases]);

  function toggle(key: FilterKey) {
    setFilter((prev) => (prev === key ? "all" : key));
  }

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    return cases.filter((c) => {
      const matchQuery = !q || c.pseudonym.toLowerCase().includes(q);
      const matchFilter =
        filter === "all"
          ? true
          : filter === "gaps"
            ? c.gap_count > 0
            : c.signal === filter;
      return matchQuery && matchFilter;
    });
  }, [cases, query, filter]);

  const filterLabel: Record<FilterKey, string> = {
    all: "All referrals",
    autism_likely: SIGNAL_META.autism_likely.label,
    consider_differential: SIGNAL_META.consider_differential.label,
    gaps: "Open evidence gaps",
  };

  return (
    <section className="space-y-5">
      {/* Context band */}
      <div className="rounded-lg border border-line bg-gradient-to-r from-brand-navy to-brand-blue px-6 py-5 text-white shadow-card">
        <h1 className="text-lg font-bold">Triage queue</h1>
        <p className="mt-1 max-w-3xl text-sm text-white/80">
          Each referral is summarized into a cited triage brief with a developmental timeline and a
          DSM-5-mapped differential. The assistant surfaces and cites evidence from the record; a
          clinician decides the pathway.
        </p>
      </div>

      {/* KPI cards — click to filter */}
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <StatCard
          label="Referrals in queue"
          value={stats.total}
          accent="bg-blue-50 text-brand-blue"
          icon={<IconUsers />}
          active={filter === "all"}
          onClick={() => setFilter("all")}
        />
        <StatCard
          label="Autism-likely"
          value={stats.likely}
          accent="bg-blue-50 text-signal-likely"
          icon={<IconTarget />}
          active={filter === "autism_likely"}
          onClick={() => toggle("autism_likely")}
        />
        <StatCard
          label="Consider differential"
          value={stats.consider}
          accent="bg-amber-50 text-signal-consider"
          icon={<IconTarget />}
          active={filter === "consider_differential"}
          onClick={() => toggle("consider_differential")}
        />
        <StatCard
          label="Open evidence gaps"
          value={stats.gaps}
          accent="bg-amber-50 text-signal-consider"
          icon={<IconAlert />}
          active={filter === "gaps"}
          onClick={() => toggle("gaps")}
        />
      </div>

      {/* Search */}
      <div className="relative max-w-sm">
        <IconSearch
          width={17}
          height={17}
          className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted"
        />
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search by name"
          className="w-full rounded-md border border-line bg-surface py-2 pl-9 pr-9 text-sm text-ink outline-none placeholder:text-muted focus:border-brand-blue focus:ring-1 focus:ring-brand-blue"
        />
        {query && (
          <button
            type="button"
            onClick={() => setQuery("")}
            aria-label="Clear search"
            className="absolute right-2.5 top-1/2 -translate-y-1/2 text-muted hover:text-ink"
          >
            <IconClose width={16} height={16} />
          </button>
        )}
      </div>

      {error && (
        <div className="rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-signal-consider">
          {error}
        </div>
      )}

      {/* Queue */}
      <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-card">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line px-5 py-3">
          <div className="flex items-center gap-2 text-sm font-semibold text-brand-navy">
            Referrals
            {filter !== "all" && (
              <button
                type="button"
                onClick={() => setFilter("all")}
                className="inline-flex items-center gap-1 rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-brand-blue"
              >
                {filterLabel[filter]}
                <IconClose width={13} height={13} />
              </button>
            )}
          </div>
          <div className="text-xs text-muted">
            {visible.length} of {cases.length} shown · synthetic cohort
          </div>
        </div>
        {visible.length === 0 && (
          <div className="px-5 py-10 text-center text-sm text-muted">
            No records match {query ? `"${query.trim()}"` : "this filter"}.
          </div>
        )}
        <ul className="divide-y divide-line">
          {visible.map((c) => {
            const meta = SIGNAL_META[c.signal];
            return (
              <li
                key={c.id}
                onClick={() => onOpen(c.id)}
                className="group flex cursor-pointer items-center gap-4 px-5 py-3.5 hover:bg-blue-50/40"
              >
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-brand-navy/5 text-sm font-semibold text-brand-navy">
                  {initials(c.pseudonym)}
                </div>

                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-ink">{c.pseudonym}</span>
                    <span className="text-xs text-muted">· {c.age} yrs</span>
                  </div>
                  <div className="text-xs text-muted">{c.health_authority}</div>
                </div>

                <div className="hidden w-32 sm:block">
                  <EvidenceBar signal={c.signal} />
                </div>

                <div className="w-40 shrink-0">
                  <span
                    className={`inline-flex items-center gap-2 rounded-full border px-2.5 py-1 text-xs font-medium ${meta.chip}`}
                  >
                    <span className={`h-1.5 w-1.5 rounded-full ${meta.dot}`} />
                    {meta.label}
                  </span>
                </div>

                <div className="hidden w-24 shrink-0 items-center gap-1.5 text-sm text-muted md:flex">
                  <IconDocuments className="text-muted" width={16} height={16} />
                  {c.document_count} docs
                </div>

                <div className="w-20 shrink-0 text-sm">
                  {c.gap_count > 0 ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2 py-0.5 text-xs font-medium text-signal-consider">
                      <IconAlert width={13} height={13} />
                      {c.gap_count} gap{c.gap_count > 1 ? "s" : ""}
                    </span>
                  ) : (
                    <span className="text-xs text-muted">No gaps</span>
                  )}
                </div>

                <span className="inline-flex items-center gap-1 text-sm font-medium text-brand-blue">
                  Review
                  <IconArrow width={16} height={16} className="transition-transform group-hover:translate-x-0.5" />
                </span>
              </li>
            );
          })}
        </ul>
      </div>

      <div className="flex flex-wrap gap-4 text-xs text-muted">
        {Object.values(SIGNAL_META).map((m) => (
          <span key={m.label} className="inline-flex items-center gap-1.5">
            <span className={`h-2 w-2 rounded-full ${m.dot}`} />
            {m.label}
          </span>
        ))}
      </div>
    </section>
  );
}
