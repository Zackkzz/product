import type { ButtonHTMLAttributes } from "react";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  caption?: string;
  label: string;
  tone?: "primary" | "secondary";
  direction?: "next" | "back";
};

/** Shared task action; native button behavior and accessible names stay with the caller. */
export function WorkflowAction({ caption, label, tone = "primary", direction = "next", className = "", ...props }: Props) {
  return <button type="button" {...props} className={`workflow-action workflow-action-${tone} ${className}`}>
    <span className="workflow-action-label">{caption && <small>{caption}</small>}<strong>{label}</strong></span>
    <span className="workflow-action-arrow"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d={direction === "back" ? "M17 10H4m5-5-5 5 5 5" : "M3 10h13m-5-5 5 5-5 5"} stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" /></svg></span>
  </button>;
}
