import { useId, useRef, useState } from "react";
import { DECISION_LIMIT, type Differential } from "../contracts";


type Props = { values: Differential[]; onChange: (index: number, field: keyof Differential, value: string) => void };

/** Keep every hypothesis and its evidence controlled by the consultation attempt. */
export function DifferentialForm({ values, onChange }: Props) {
  const [active, setActive] = useState(0);
  const id = useId();
  const tabs = useRef<Array<HTMLButtonElement | null>>([]);
  const fields = (index: number) => <div className="differential-fields"><label><span className="diff-field-label">Possible diagnosis</span><input maxLength={DECISION_LIMIT} value={values[index].diagnosis} onChange={(event) => onChange(index, "diagnosis", event.target.value)} /></label><label><span className="diff-field-label">Supporting evidence</span><textarea maxLength={DECISION_LIMIT} value={values[index].evidence} onChange={(event) => onChange(index, "evidence", event.target.value)} rows={3} /></label></div>;
  return <div className="differential-form diff-focus">
    <div className="diff-tabs" role="tablist" aria-label="Differential diagnoses">{values.map((item, index) => <button type="button" key={index} role="tab" id={`${id}-tab-${index}`} aria-controls={`${id}-panel`} aria-selected={active === index} tabIndex={active === index ? 0 : -1} ref={(node) => { tabs.current[index] = node; }} onClick={() => setActive(index)} onKeyDown={(event) => {
      const next = event.key === "ArrowRight" || event.key === "ArrowDown" ? (active + 1) % values.length : event.key === "ArrowLeft" || event.key === "ArrowUp" ? (active + values.length - 1) % values.length : event.key === "Home" ? 0 : event.key === "End" ? values.length - 1 : null;
      if (next !== null) { event.preventDefault(); setActive(next); tabs.current[next]?.focus(); }
    }}><span>{String(index + 1).padStart(2, "0")}</span><strong>{item.diagnosis || `Differential ${index + 1}`}</strong></button>)}</div>
    <section className="diff-focus-panel" role="tabpanel" id={`${id}-panel`} aria-labelledby={`${id}-tab-${active}`}><h2>Differential {String(active + 1).padStart(2, "0")}</h2>{fields(active)}</section>
  </div>;
}
