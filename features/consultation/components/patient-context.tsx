import type { CaseData } from "../contracts";

export function PatientContext({ caseData }: { caseData: CaseData }) {
  return (
    <section className="case-summary" aria-label="Patient details">
      <div className="patient-identity"><span className="patient-avatar" aria-hidden="true">{caseData.name[0]}</span><div><strong>{caseData.name}</strong><span>{caseData.breed} · {caseData.ageYears} years · {caseData.sex}</span></div></div>
      <p className="patient-concern"><span>Presenting concern</span>{caseData.presentingConcern}</p>
      <span className="patient-kind">Fictional patient</span>
    </section>
  );
}
