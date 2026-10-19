import type { CaseData } from "../contracts";

export function PatientContext({ caseData }: { caseData: CaseData }) {
  return (
    <div className="case-summary">
      <span className="eyebrow">ACTIVE CASE · {caseData.id.toUpperCase()}</span>
      <div className="patient-identity"><span className="patient-avatar">{caseData.name[0]}</span><div><strong>{caseData.name}</strong><span>{caseData.breed} · {caseData.ageYears} years</span></div></div>
      <div className="case-facts"><span>{caseData.sex}</span><span>Presenting concern: {caseData.presentingConcern}</span></div>
      <p className="review-note">Fictional teaching case. Local model: {caseData.inferenceMode === "scripted" ? "scripted mode" : caseData.inferenceModel}. Dialogue and feedback are unreviewed; examination and investigation findings are fixed prototype content.</p>
    </div>
  );
}
