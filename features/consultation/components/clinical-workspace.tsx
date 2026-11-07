import type { ReactNode } from "react";

export function ClinicalWorkspace({ progress, content, patient, mainClassName = "" }: { progress: ReactNode; content: ReactNode; patient: ReactNode; mainClassName?: string }) {
  return <div className="workspace"><aside className="progress-panel">{progress}</aside><main className={`main-panel ${mainClassName}`}>{patient}{content}</main></div>;
}
