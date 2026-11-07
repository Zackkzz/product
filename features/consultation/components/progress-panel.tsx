import type { Phase } from "../contracts";

export const consultationPhases: { key: Phase; label: string; short: string }[] = [
  { key: "history", label: "Owner history", short: "History" },
  { key: "differentials", label: "Initial differentials", short: "Differentials" },
  { key: "examination", label: "Physical examination", short: "Examination" },
  { key: "investigations", label: "Investigations & decision", short: "Decision" },
  { key: "debrief", label: "Debrief", short: "Debrief" },
];

export function ProgressPanel({ phase }: { phase: Phase }) {
  const current = consultationPhases.findIndex((item) => item.key === phase);
  return (
    <nav className="progress" aria-label="Consultation progress"><h2>Consultation</h2>
      {consultationPhases.map((item, index) => (
        <div className={`progress-item ${index === current ? "active" : ""} ${index < current ? "complete" : ""}`} key={item.key} aria-current={index === current ? "step" : undefined}>
          <span className="progress-number">{index < current ? "✓" : String(index + 1).padStart(2, "0")}</span>
          <span className="progress-copy"><strong>{item.label}</strong><small aria-hidden="true">{item.short}</small></span>
        </div>
      ))}
    </nav>
  );
}
