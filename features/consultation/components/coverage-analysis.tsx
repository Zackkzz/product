import type { Score } from "../contracts";

function sourceLabel(source: string) {
  const question = source.match(/^questions\[(\d+)\]$/);
  if (question) return `Owner question ${Number(question[1]) + 1}`;
  const differential = source.match(/^differentials\[(\d+)\]\.(diagnosis|evidence)$/);
  if (differential) return `Differential ${Number(differential[1]) + 1} · ${differential[2]}`;
  if (source.startsWith("selectedTests.")) return "Selected investigation";
  return ({ revision: "Examination reasoning", note: "Clinical note", finalDiagnosis: "Preferred diagnosis", management: "Management decision" } as Record<string, string>)[source] ?? source;
}

export function CoverageAnalysis({ score }: { score: Score }) {
  return <>
    <ul>{score.indicators.map((indicator) => <li className={indicator.met ? "yes" : "no"} key={indicator.label}>
      <div className="coverage-point">
        <strong>{indicator.label}</strong><small className="coverage-status">{indicator.met ? "Met" : "Still to cover"}</small>
        {indicator.analysis && <p>{indicator.analysis}</p>}
        {indicator.evidence?.map((evidence, index) => <blockquote key={`${evidence.source}-${index}`}>
          <p>“{evidence.quote}”</p><cite>{sourceLabel(evidence.source)}</cite>
        </blockquote>)}
      </div>
    </li>)}</ul>
  </>;
}
