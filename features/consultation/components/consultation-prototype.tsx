"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "../api";
import type { CaseData, Differential, Feedback, Finding, InferenceSource, InvestigationResult, Message, Phase, Score } from "../contracts";
import { ClinicalWorkspace } from "./clinical-workspace";
import { PatientContext } from "./patient-context";
import { ProgressPanel, consultationPhases } from "./progress-panel";
import { PrototypeState } from "./prototype-state";

const emptyScore: Score = { total: 0, max: 5, indicators: [] };

function Logo() {
  return (
    <div className="logo-lockup" aria-label="VetSim">
      <span className="logo-mark">✳</span>
      <span>vet<span className="logo-accent">sim</span><small>STUDIO</small></span>
    </div>
  );
}

export function ConsultationPrototype() {
  const [caseData, setCaseData] = useState<CaseData | null>(null);
  const [apiError, setApiError] = useState("");
  const [busy, setBusy] = useState(false);
  const [phase, setPhase] = useState<Phase>("library");
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [differentials, setDifferentials] = useState<Differential[]>(Array.from({ length: 3 }, () => ({ diagnosis: "", evidence: "" })));
  const [revision, setRevision] = useState("");
  const [findings, setFindings] = useState<Finding[]>([]);
  const [selectedTests, setSelectedTests] = useState<string[]>([]);
  const [results, setResults] = useState<InvestigationResult[]>([]);
  const [note, setNote] = useState("");
  const [finalDiagnosis, setFinalDiagnosis] = useState("");
  const [management, setManagement] = useState("");
  const [feedback, setFeedback] = useState<Feedback | null>(null);

  useEffect(() => {
    apiRequest<CaseData>("/api/case")
      .then((data) => {
        setCaseData(data);
        setMessages([{ role: "owner", text: data.openingStatement }]);
      })
      .catch(() => setApiError("The Python case service is unavailable. Restart the prototype and reload this page."));
  }, []);

  const askOwner = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || busy) return;
    setBusy(true); setApiError("");
    try {
      const { reply, source } = await apiRequest<{ reply: string; source: InferenceSource }>("/api/owner", { question: trimmed, history: messages });
      setMessages((previous) => [...previous, { role: "student", text: trimmed }, { role: "owner", text: reply, source }]);
      setQuestion("");
    } catch {
      setApiError("The owner could not respond. Try again.");
    } finally {
      setBusy(false);
    }
  };

  const showExamination = async () => {
    setBusy(true); setApiError("");
    try {
      const data = await apiRequest<{ findings: Finding[] }>("/api/examination", {});
      setFindings(data.findings);
      setPhase("examination");
    } catch {
      setApiError("The examination could not be loaded. Try again.");
    } finally {
      setBusy(false);
    }
  };

  const showResults = async () => {
    setBusy(true); setApiError("");
    try {
      const data = await apiRequest<{ results: InvestigationResult[] }>("/api/investigations", { ids: selectedTests });
      setResults(data.results);
    } catch {
      setApiError("The investigation results could not be loaded. Try again.");
    } finally {
      setBusy(false);
    }
  };

  const showDebrief = async () => {
    setBusy(true); setApiError("");
    try {
      const data = await apiRequest<Feedback>("/api/debrief", { questions, differentials, revision, note, finalDiagnosis, selectedTests });
      setFeedback(data);
      setPhase("debrief");
    } catch {
      setApiError("The debrief could not be loaded. Try again.");
    } finally {
      setBusy(false);
    }
  };

  const reset = () => {
    setPhase("library"); setMessages(caseData ? [{ role: "owner", text: caseData.openingStatement }] : []); setQuestion("");
    setDifferentials(Array.from({ length: 3 }, () => ({ diagnosis: "", evidence: "" })));
    setRevision(""); setFindings([]); setSelectedTests([]); setResults([]);
    setNote(""); setFinalDiagnosis(""); setManagement(""); setFeedback(null); setApiError("");
  };

  const questions = messages.filter((message) => message.role === "student").map((message) => message.text);
  const score = feedback?.score ?? emptyScore;
  const state = { phase, messages, differentials, revision, findings, selectedTests, results, note, finalDiagnosis, management, feedback };
  const stageNumber = Math.max(0, consultationPhases.findIndex((item) => item.key === phase));

  if (!caseData) return <div className="prototype-root"><header className="topbar"><Logo /></header><main className="loading-page">{apiError || "Loading case from Python…"}</main></div>;

  let content: React.ReactNode;
  if (phase === "history") {
    content = <>
      <div className="section-heading"><span className="eyebrow">01 / CONSULTATION</span><h1>Talk with {caseData.name}’s owner</h1><p>Ask questions as you would during a consultation. Local Qwen generates owner replies from the fictional case record.</p></div>
      <div className="conversation" aria-label="Owner conversation">{messages.map((message, index) => <div className={`message ${message.role}`} key={`${index}-${message.role}`}><span className="message-avatar">{message.role === "owner" ? "O" : "Y"}</span><div><small>{message.role === "owner" ? "Molly’s owner" : "You"}{message.source === "ollama" ? " · Local Qwen" : message.source === "fallback" ? " · Scripted fallback" : message.source === "approved" ? " · Approved reply" : ""}</small><p>{message.text}</p></div></div>)}</div>
      <div className="suggestions"><span>TRY ASKING</span>{caseData.suggestedQuestions.map((prompt) => <button key={prompt} disabled={busy} onClick={() => askOwner(prompt)}>{prompt}</button>)}</div>
      <form className="chat-compose" onSubmit={(event) => { event.preventDefault(); askOwner(question); }}><input value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask the owner a question…" aria-label="Question for Molly's owner" /><button type="submit" disabled={!question.trim() || busy}>{busy ? "Sending…" : "Send ↗"}</button></form>
      <div className="stage-footer"><span>{questions.length} question{questions.length === 1 ? "" : "s"} asked</span><button className="primary-button" onClick={() => setPhase("differentials")}>Continue to differentials <span>→</span></button></div>
    </>;
  } else if (phase === "differentials") {
    content = <>
      <div className="section-heading"><span className="eyebrow">02 / CLINICAL REASONING</span><h1>What could be going on?</h1><p>Rank up to three initial differential diagnoses and record the evidence behind each one before seeing the examination.</p></div>
      <div className="differential-list">{differentials.map((item, index) => <div className="differential-row" key={index}><div className="rank">{String(index + 1).padStart(2, "0")}</div><div className="differential-fields"><label>Possible diagnosis<input value={item.diagnosis} onChange={(event) => setDifferentials((previous) => previous.map((d, i) => i === index ? { ...d, diagnosis: event.target.value } : d))} placeholder={index === 0 ? "Your leading possibility" : "Another possibility"} /></label><label>Supporting evidence<textarea value={item.evidence} onChange={(event) => setDifferentials((previous) => previous.map((d, i) => i === index ? { ...d, evidence: event.target.value } : d))} placeholder="What in the history supports or argues against it?" rows={2} /></label></div></div>)}</div>
      <div className="stage-footer"><button className="text-button" onClick={() => setPhase("history")}>← Back to history</button><button className="primary-button" disabled={busy} onClick={showExamination}>Submit & view examination <span>→</span></button></div>
    </>;
  } else if (phase === "examination") {
    content = <>
      <div className="section-heading"><span className="eyebrow">03 / PHYSICAL EXAMINATION</span><h1>New findings. New thinking.</h1><p>These findings are fictional prototype content. Revisit your initial list before ordering tests.</p></div>
      <div className="findings-grid">{findings.map((finding) => <div key={finding.label}><span>{finding.label}</span><strong>{finding.title}</strong><p>{finding.description}</p></div>)}</div>
      <label className="field-block">How does the examination change your reasoning?<textarea value={revision} onChange={(event) => setRevision(event.target.value)} placeholder="Which possibilities moved up or down, and why?" rows={5} /></label>
      <div className="stage-footer"><button className="text-button" onClick={() => setPhase("differentials")}>← Back to differentials</button><button className="primary-button" onClick={() => setPhase("investigations")}>Choose investigations <span>→</span></button></div>
    </>;
  } else if (phase === "investigations") {
    content = <>
      <div className="section-heading"><span className="eyebrow">04 / INVESTIGATE & DECIDE</span><h1>Build your clinical picture</h1><p>Select investigations, review their fictional results, then record your final decision.</p></div>
      <div className="subsection"><div className="subsection-title"><h2>Request investigations</h2><span>Select any that inform your reasoning</span></div><div className="test-grid">{caseData.investigations.map((test) => <button className={`test-option ${selectedTests.includes(test.id) ? "selected" : ""}`} key={test.id} onClick={() => { setSelectedTests((previous) => previous.includes(test.id) ? previous.filter((id) => id !== test.id) : [...previous, test.id]); setResults([]); }}><span className="check">{selectedTests.includes(test.id) ? "✓" : ""}</span>{test.label}</button>)}</div><button className="secondary-button" disabled={selectedTests.length === 0 || busy} onClick={showResults}>View selected results</button></div>
      {results.length > 0 && <div className="results-list"><span className="eyebrow">SIMULATED RESULTS</span>{results.map((test) => <div key={test.id}><strong>{test.label}</strong><p>{test.result}</p></div>)}</div>}
      <div className="decision-fields"><label className="field-block">Patient summary / clinical note<textarea value={note} onChange={(event) => setNote(event.target.value)} rows={4} placeholder="Summarise the presenting problem, key evidence, and your interpretation…" /></label><label className="field-block">Preferred diagnosis<input value={finalDiagnosis} onChange={(event) => setFinalDiagnosis(event.target.value)} placeholder="Your leading diagnosis" /></label><label className="field-block">Management decision<textarea value={management} onChange={(event) => setManagement(event.target.value)} rows={3} placeholder="What would you do next?" /></label></div>
      <div className="stage-footer"><button className="text-button" onClick={() => setPhase("examination")}>← Back to examination</button><button className="primary-button" disabled={busy} onClick={showDebrief}>Finish case & view debrief <span>→</span></button></div>
    </>;
  } else {
    content = <>
      <div className="section-heading"><span className="eyebrow">05 / FORMATIVE DEBRIEF</span><h1>Your case review</h1><p>The checklist is fixed. The additional comment may be generated by local Qwen. Neither has been reviewed by a veterinary educator.</p></div>
      <div className="score-card"><div><span className="eyebrow">PRACTICE CHECKLIST</span><strong>{score.total}<small> / {score.max}</small></strong><p>Indicators explored in this demo</p></div><div className="score-bars">{score.indicators.map((indicator) => <span className={indicator.met ? "met" : ""} key={indicator.label} />)}</div></div>
      <div className="debrief-grid"><div className="debrief-card"><span className="eyebrow">WHAT YOU COVERED</span><ul>{score.indicators.map((indicator) => <li className={indicator.met ? "yes" : "no"} key={indicator.label}>{indicator.label}</li>)}</ul></div><div className="debrief-card"><span className="eyebrow">CASE TEACHING POINT</span><h2>Connect the pattern</h2><p>{feedback?.teachingPoint}</p><p>{feedback?.teachingCaveat}</p></div></div>
      {feedback && <div className="ai-feedback"><span className="eyebrow">{feedback.feedbackSource === "ollama" ? "LOCAL QWEN COMMENT" : "SCRIPTED FALLBACK COMMENT"}</span><p>{feedback.personalizedFeedback}</p></div>}
      <div className="your-work"><span className="eyebrow">YOUR DECISION</span><p><strong>Preferred diagnosis:</strong> {finalDiagnosis || "Not recorded"}</p><p><strong>Clinical note:</strong> {note || "Not recorded"}</p><p><strong>Management:</strong> {management || "Not recorded"}</p></div>
      <div className="stage-footer"><button className="text-button" onClick={() => setPhase("investigations")}>← Review decision</button><button className="primary-button" onClick={reset}>Try the case again <span>↻</span></button></div>
    </>;
  }

  const progress = <ProgressPanel phase={phase} />;
  const contentWithError = <>{apiError && <div className="api-error" role="alert">{apiError}</div>}{content}</>;
  const side = <><PatientContext caseData={caseData} /><div className="session-meta"><span>SESSION</span><strong>{phase === "debrief" ? "Case complete" : `Step ${stageNumber + 1} of 5`}</strong><small>Progress is kept in this tab only</small></div><PrototypeState state={state} /></>;

  return <div className="prototype-root">
    <header className="topbar"><Logo /><div className="topbar-middle"><span className="topbar-dot" /> INTERACTIVE CLINICAL PRACTICE <span className="topbar-separator">/</span> PROTOTYPE</div><div className="topbar-right"><span className="fiction-label">FICTIONAL CASE</span><span className="profile-circle">VS</span></div></header>
    {phase === "library" ? <main className="library-page"><div className="library-intro"><span className="eyebrow">CASE LIBRARY / PROTOTYPE</span><h1>Practice the decisions<br /><em>before they matter.</em></h1><p>Work through a realistic consultation from the first owner question to your final clinical decision. One fictional case is available in this prototype.</p><div className="library-stats"><div><strong>01</strong><span>CASE AVAILABLE</span></div><div><strong>05</strong><span>LEARNING STAGES</span></div><div><strong>∞</strong><span>RETRIES</span></div></div></div><article className="case-card"><div className="case-card-top"><span className="case-icon">✳</span><span className="case-tag">BEGINNER · {caseData.species.toUpperCase()}</span></div><div className="case-card-body"><span className="eyebrow">CASE 001</span><h2>Meet {caseData.name}</h2><p>A {caseData.ageYears}-year-old {caseData.breed.toLowerCase()} with {caseData.presentingConcern}. Her owner is concerned about recent changes at home.</p><div className="case-card-details"><span>OWNER INTERVIEW</span><span>DIAGNOSTIC REASONING</span><span>DEBRIEF</span></div></div><button className="start-button" onClick={() => setPhase("history")}>Start consultation <span>↗</span></button></article><div className="library-footnote">Built from the supplied fictional Molly example. No case content has been educator reviewed.</div></main> : <ClinicalWorkspace progress={progress} content={contentWithError} side={side} />}
  </div>;
}
