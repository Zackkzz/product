import { useId } from "react";
import type { Investigation, InvestigationResult } from "../contracts";

function discipline(label: string) {
  if (/\band\b|;/.test(label)) return "Combined assessment";
  if (/radiograph|imaging|ultrasound/i.test(label)) return "Diagnostic imaging";
  if (/urinalysis/i.test(label)) return "Urine analysis";
  if (/complete blood count/i.test(label)) return "Haematology";
  if (/glucose|lipase|bloodwork/i.test(label)) return "Biochemistry";
  if (/cytology/i.test(label)) return "Cytology";
  return "Case-specific assessment";
}

type Props = {
  patientName: string;
  investigations: Investigation[];
  selected: string[];
  results: InvestigationResult[];
  busy: boolean;
  onToggle: (id: string) => void;
  onClear: () => void;
  onRequest: () => void;
};

/** The request draft and released reports are separate: editing a draft never erases findings. */
export function InvestigationWorkspace({ patientName, investigations, selected, results, busy, onToggle, onClear, onRequest }: Props) {
  const headingId = useId();
  const selectedItems = investigations.filter((item) => selected.includes(item.id));
  const reported = new Set(results.map((item) => item.id));
  const newCount = selectedItems.filter((item) => !reported.has(item.id)).length;
  return <div className="investigation-workspace">
    <section className="investigation-order" aria-labelledby={headingId}>
      <div className="investigation-section-heading"><h2 id={headingId}>Request investigations</h2><span>{investigations.length} available</span></div>
      <div className="investigation-order-layout">
        <fieldset className="investigation-catalogue" disabled={busy}>
          <legend className="sr-only">Available investigations</legend>
          <div className="investigation-column-head" aria-hidden="true"><span>Investigation</span><span>Request status</span></div>
          {investigations.map((item) => <label className={`investigation-row${selected.includes(item.id) ? " is-selected" : ""}`} key={item.id}>
            <input type="checkbox" checked={selected.includes(item.id)} onChange={() => onToggle(item.id)} aria-label={item.label} />
            <span className="investigation-test-name"><strong>{item.label}</strong><small>{discipline(item.label)}</small></span>
            <span className={`investigation-request-status${reported.has(item.id) ? " has-report" : ""}`}>{reported.has(item.id) ? "Report available" : selected.includes(item.id) ? "Selected" : "Not requested"}</span>
          </label>)}
        </fieldset>
            <div className="investigation-request-summary">
              <div className="investigation-summary-heading"><h3>Request summary</h3><span>{selectedItems.length} selected</span></div>
              {selectedItems.length ? <ul>{selectedItems.map((item) => <li key={item.id}><span>{item.label}</span><button type="button" disabled={busy} onClick={() => onToggle(item.id)} aria-label={`Remove ${item.label}`}><svg width="16" height="16" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m5 5 10 10M15 5 5 15" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" /></svg></button></li>)}</ul> : <p className="investigation-empty-selection">Select investigations from the catalogue.</p>}
              <div className="investigation-request-actions">
                <button className="clinical-request request-solid" type="button" aria-label={busy ? "Please wait…" : "Request investigations"} disabled={busy || newCount === 0} aria-busy={busy} onClick={onRequest}><svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M8 3H5v18h14V7l-4-4H8Zm6 0v5h5M8 12h8M8 16h5" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg><span>{busy ? "Requesting…" : "Request investigations"}</span><b aria-hidden="true">{newCount}</b></button>
                {selectedItems.length > 0 && <button className="text-button" type="button" disabled={busy} onClick={onClear}>Clear selection</button>}
              </div>
            </div>
      </div>
    </section>
    <section className="investigation-reports" aria-labelledby={`${headingId}-reports`}>
      <div className="investigation-section-heading"><h2 id={`${headingId}-reports`}>Investigation reports</h2><span role="status" aria-live="polite">{results.length ? `${results.length} available` : "Not requested"}</span></div>
      {results.length ? <div className="investigation-report-sheet results-list">
        <div className="investigation-report-header"><strong>{patientName}</strong><span>Simulated case report</span></div>
        <dl>{results.map((item) => <div className="investigation-report-entry" key={item.id}><dt>{item.label}<span>Qualitative finding</span></dt><dd>{item.result}</dd></div>)}</dl>
      </div> : <div className="investigation-reports-empty"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M8 3H5v18h14V7l-4-4H8Zm6 0v5h5M8 12h8M8 16h6" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" /></svg><div><h3>No reports requested</h3><p>Select investigations and submit your request.</p></div></div>}
    </section>
  </div>;
}
