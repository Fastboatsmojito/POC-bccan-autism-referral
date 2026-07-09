import type { Signal } from "./types";

export const SIGNAL_META: Record<
  Signal,
  { label: string; dot: string; text: string; chip: string }
> = {
  autism_likely: {
    label: "Autism-likely",
    dot: "bg-signal-likely",
    text: "text-signal-likely",
    chip: "bg-blue-50 text-signal-likely border-blue-200",
  },
  consider_differential: {
    label: "Consider differential",
    dot: "bg-signal-consider",
    text: "text-signal-consider",
    chip: "bg-amber-50 text-signal-consider border-amber-200",
  },
  needs_info: {
    label: "Needs more info",
    dot: "bg-signal-info",
    text: "text-signal-info",
    chip: "bg-slate-100 text-signal-info border-slate-300",
  },
};

export const DOMAIN_LABEL: Record<string, string> = {
  social_communication: "Social communication & interaction",
  restricted_repetitive: "Restricted / repetitive behaviour",
};

export const LEVEL_LABEL: Record<string, string> = {
  low: "Limited evidence",
  mixed: "Mixed evidence",
  high: "Strong evidence",
  untested: "Not assessed",
};

export const PATHWAYS = [
  { id: "proceed", label: "Proceed to assessment" },
  { id: "redirect", label: "Redirect to other service" },
  { id: "econsult", label: "eConsult first" },
  { id: "more_info", label: "Request more information" },
];

export const PATHWAY_LABEL: Record<string, string> = Object.fromEntries(
  PATHWAYS.map((p) => [p.id, p.label])
);

export function formatTime(iso: string): string {
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleString();
}

export function formatRelative(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const secs = Math.round((Date.now() - d.getTime()) / 1000);
  if (secs < 45) return "just now";
  const mins = Math.round(secs / 60);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.round(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.round(hrs / 24);
  if (days < 7) return `${days}d ago`;
  return d.toLocaleDateString();
}
