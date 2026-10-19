import type { ReactNode } from "react";

export function ClinicalWorkspace({ progress, content, side }: { progress: ReactNode; content: ReactNode; side: ReactNode }) {
  return <div className="workspace"><aside className="progress-panel">{progress}</aside><main className="main-panel">{content}</main><aside className="context-panel">{side}</aside></div>;
}
