"use client";

import { useEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import { ApiError, apiRequest } from "../api";
import { DECISION_LIMIT, QUESTION_LIMIT } from "../contracts";
import { useLocalVoice } from "../use-local-voice";
import type { CaseData, CaseSummary, Differential, Feedback, Finding, InferenceSource, InvestigationResult, Message, Phase, Score } from "../contracts";
import { CoverageAnalysis } from "./coverage-analysis";
import { ClinicalWorkspace } from "./clinical-workspace";
import { InvestigationWorkspace } from "./investigation-workspace";
import { WorkflowAction } from "./workflow-action";
import { OwnerConversation } from "./owner-conversation";
import { DifferentialForm } from "./differential-form";
import { PatientContext } from "./patient-context";
import { ProgressPanel } from "./progress-panel";
import { PrototypeState } from "./prototype-state";

const emptyScore: Score = { total: 0, max: 5, indicators: [] };

function Logo() {
  return (
    <div className="logo-lockup" aria-label="VetTutor">
      <span className="logo-mark" aria-hidden="true"><svg width="24" height="24" viewBox="0 0 24 24" fill="none"><path d="M9 4h6v5h5v6h-5v5H9v-5H4V9h5V4Z" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" /></svg></span>
      <span>Vet<span className="logo-accent">Tutor</span><small>Clinical practice</small></span>
    </div>
  );
}

function serviceMessage(error: unknown, fallback: string) {
  return error instanceof ApiError && error.code ? error.message : fallback;
}

export function ConsultationPrototype({ showDiagnostics = false }: { showDiagnostics?: boolean }) {
  // Leaving or restarting an attempt invalidates any pending response from that attempt.
  const requestVersion = useRef(0);
  const request = useRef<AbortController | null>(null);
  const turn = useRef<{ id: string; text: string } | null>(null);
  const turnSequence = useRef(0);
  const [catalogRequest, setCatalogRequest] = useState(0);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const caseStripRef = useRef<HTMLDivElement>(null);
  const caseScrollPositions = useRef(new WeakMap<HTMLDivElement, number>());
  const conversationRef = useRef<HTMLDivElement>(null);
  const mainHeadingRef = useRef<HTMLHeadingElement>(null);
  const followTranscript = useRef(true);
  const recordTransition = useRef<ViewTransition | null>(null);
  const [cases, setCases] = useState<CaseSummary[]>([]);
  const [selectedCaseId, setSelectedCaseId] = useState<string | null>(null);
  const [caseStripBounds, setCaseStripBounds] = useState({ left: false, right: false });
  const [caseData, setCaseData] = useState<CaseData | null>(null);
  const [apiError, setApiError] = useState("");
  const [busy, setBusy] = useState(false);
  const [phase, setPhase] = useState<Phase>("library");
  const [messages, setMessages] = useState<Message[]>([]);
  const [messageArrival, setMessageArrival] = useState<number | null>(null);
  const [question, setQuestion] = useState("");
  const [pendingQuestion, setPendingQuestion] = useState("");
  const voice = useLocalVoice(`${caseData?.id ?? ""}:${phase}`, (text) => setQuestion((current) => [current.trim(), text].filter(Boolean).join(" ")));
  const { listening, transcribing, starting: voiceStarting } = voice;
  const [differentials, setDifferentials] = useState<Differential[]>(Array.from({ length: 3 }, () => ({ diagnosis: "", evidence: "" })));
  const [revision, setRevision] = useState("");
  const [findings, setFindings] = useState<Finding[]>([]);
  const [selectedTests, setSelectedTests] = useState<string[]>([]);
  const [results, setResults] = useState<InvestigationResult[]>([]);
  const [note, setNote] = useState("");
  const [finalDiagnosis, setFinalDiagnosis] = useState("");
  const [management, setManagement] = useState("");
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const [reviewedDecision, setReviewedDecision] = useState({ note: "", finalDiagnosis: "", management: "" });

  const beginRequest = () => {
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    return { version: ++requestVersion.current, signal: controller.signal };
  };

  useEffect(() => {
    const controller = new AbortController();
    apiRequest<{ cases: CaseSummary[] }>("/api/cases", undefined, controller.signal)
      .then((data) => {
        if (!Array.isArray(data?.cases)) throw new Error("Invalid case list");
        setCases(data.cases);
      })
      .catch(() => {
        if (!controller.signal.aborted) setApiError("The case library could not load. Try again.");
      })
      .finally(() => {
        if (!controller.signal.aborted) setCatalogLoading(false);
      });
    return () => controller.abort();
  }, [catalogRequest]);

  useEffect(() => {
    if (phase !== "library") return;
    const strip = caseStripRef.current;
    if (!strip) return;
    const updateBounds = () => setCaseStripBounds({
      left: strip.scrollTop > 1,
      right: strip.scrollTop + strip.clientHeight < strip.scrollHeight - 1,
    });
    updateBounds();
    window.addEventListener("resize", updateBounds);
    return () => {
      window.removeEventListener("resize", updateBounds);
    };
  }, [cases.length, phase]);

  // Stage navigation replaces the focused control; give the next task a clear keyboard entry.
  useEffect(() => {
    const heading = mainHeadingRef.current;
    if (!heading) return;
    heading.focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [phase, cases.length]);

  // Follow new replies only when the student has not scrolled away to read history.
  useEffect(() => {
    const transcript = conversationRef.current;
    if (phase !== "history" || !transcript || !followTranscript.current) return;
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    transcript.scrollTo({ top: transcript.scrollHeight, behavior: reducedMotion || messages.length <= 1 ? "auto" : "smooth" });
  }, [messages, phase, pendingQuestion, busy]);

  useEffect(() => {
    if (phase !== "history" && messageArrival !== null) setMessageArrival(null);
  }, [phase, messageArrival]);

  const animateCaseStrip = (event: React.UIEvent<HTMLDivElement>) => {
    const strip = event.currentTarget;
    const previous = caseScrollPositions.current.get(strip) ?? 0;
    const delta = strip.scrollTop - previous;
    caseScrollPositions.current.set(strip, strip.scrollTop);
    const bounds = { left: strip.scrollTop > 1, right: strip.scrollTop + strip.clientHeight < strip.scrollHeight - 1 };
    setCaseStripBounds((current) => current.left === bounds.left && current.right === bounds.right ? current : bounds);
    if (Math.abs(delta) < 2 || !strip.clientHeight || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const motionStyle = getComputedStyle(strip);
    const duration = Number.parseFloat(motionStyle.getPropertyValue("--case-motion-duration")) || 240;
    const configuredIntensity = Number.parseFloat(motionStyle.getPropertyValue("--case-motion-intensity"));
    const intensity = Number.isFinite(configuredIntensity) ? configuredIntensity : .55;
    const viewport = strip.getBoundingClientRect();
    const cards = Array.from(strip.querySelectorAll<HTMLButtonElement>(".case-dossier-tab")).filter((card) => {
      const box = card.getBoundingClientRect();
      return box.bottom > viewport.top && box.top < viewport.bottom;
    });
    // Only our short scroll effects are replaced; focus and hover transitions remain independent.
    cards.forEach((card) => {
      if (typeof card.animate !== "function") return;
      card.getAnimations().filter((animation) => animation.id === "case-scroll-focus").forEach((animation) => animation.cancel());
      const animation = card.animate([
        { filter: `blur(${intensity * 1.7}px)`, opacity: .65 },
        { filter: "blur(0)", opacity: 1 },
      ], { duration, easing: "cubic-bezier(.16,1,.3,1)" });
      animation.id = "case-scroll-focus";
    });
  };

  const syncCaseStrip = (event: React.SyntheticEvent<HTMLDivElement>) => {
    const strip = event.currentTarget.querySelector<HTMLDivElement>(".case-dossier-tabs");
    if (!strip) return;
    caseStripRef.current = strip;
    setCaseStripBounds({ left: strip.scrollTop > 1, right: strip.scrollTop + strip.clientHeight < strip.scrollHeight - 1 });
  };

  const moveCaseStrip = (direction: -1 | 1) => {
    const strip = caseStripRef.current;
    if (strip) strip.scrollBy({ top: direction * Math.max(160, strip.clientHeight * 0.7), behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  };

  useEffect(() => () => {
    ++requestVersion.current;
    request.current?.abort();
    recordTransition.current?.skipTransition();
    document.documentElement.classList.remove("record-handoff");
  }, []);

  const askOwner = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || !caseData || busy || listening || transcribing || voiceStarting) return;
    if ([...trimmed].length > QUESTION_LIMIT) {
      setApiError("Keep each question under " + QUESTION_LIMIT + " characters.");
      return;
    }
    voice.stopAll();
    const { version, signal } = beginRequest();
    const submittedDraft = question;
    if (turn.current?.text !== trimmed) turn.current = { id: String(++turnSequence.current), text: trimmed };
    const turnId = turn.current.id;
    setBusy(true); setApiError(""); setPendingQuestion(trimmed);
    try {
      const { reply, source, messageId } = await apiRequest<{ reply: string; source: InferenceSource; messageId: string }>("/api/owner", { caseId: caseData.id, attemptId: caseData.attemptId, question: trimmed, turnId }, signal);
      if (version !== requestVersion.current) return;
      if (typeof reply !== "string" || !reply.trim() || source !== "scx") throw new Error("Invalid owner response");
      setMessageArrival(window.matchMedia("(prefers-reduced-motion: reduce)").matches ? null : messages.length);
      setMessages((previous) => [...previous, { role: "student", text: trimmed }, { role: "owner", text: reply, source, messageId }]);
      turn.current = null;
      if (submittedDraft.trim() === trimmed) {
        setQuestion((draft) => draft === submittedDraft ? "" : draft);
      }
    } catch (error) {
      if (version !== requestVersion.current) return;
      setQuestion((draft) => draft || trimmed);
      setApiError(serviceMessage(error, "The owner could not respond. Please try again."));
    } finally {
      if (version === requestVersion.current) { setBusy(false); setPendingQuestion(""); }
    }
  };

  const showExamination = async () => {
    if (!caseData || busy) return;
    const { version, signal } = beginRequest();
    setBusy(true); setApiError("");
    try {
      const data = await apiRequest<{ findings: Finding[] }>("/api/examination", { caseId: caseData.id, attemptId: caseData.attemptId }, signal);
      if (version !== requestVersion.current) return;
      if (!Array.isArray(data?.findings)) throw new Error("Invalid examination response");
      setFindings(data.findings);
      setPhase("examination");
    } catch (error) {
      if (version !== requestVersion.current) return;
      setApiError(serviceMessage(error, "The examination could not be loaded. Try again."));
    } finally {
      if (version === requestVersion.current) setBusy(false);
    }
  };

  const showResults = async () => {
    if (!caseData || busy) return;
    const { version, signal } = beginRequest();
    setBusy(true); setApiError("");
    try {
      const data = await apiRequest<{ results: InvestigationResult[] }>("/api/investigations", { caseId: caseData.id, attemptId: caseData.attemptId, ids: selectedTests.filter((id) => !results.some((item) => item.id === id)) }, signal);
      if (version !== requestVersion.current) return;
      if (!Array.isArray(data?.results)) throw new Error("Invalid investigation response");
      setResults((previous) => [...previous.filter((item) => !data.results.some((next) => next.id === item.id)), ...data.results]);
    } catch (error) {
      if (version !== requestVersion.current) return;
      setApiError(serviceMessage(error, "The investigation results could not be loaded. Try again."));
    } finally {
      if (version === requestVersion.current) setBusy(false);
    }
  };

  const showDebrief = async () => {
    if (!caseData || busy) return;
    const { version, signal } = beginRequest();
    setBusy(true); setApiError("");
    const decision = { note, finalDiagnosis, management };
    try {
      const data = await apiRequest<Feedback>("/api/debrief", { caseId: caseData.id, attemptId: caseData.attemptId, differentials, revision, ...decision }, signal);
      if (version !== requestVersion.current) return;
      if (!Array.isArray(data?.score?.indicators) || typeof data.personalizedFeedback !== "string") {
        throw new Error("The debrief response could not be read. Please try again.");
      }
      setFeedback(data);
      setReviewedDecision(decision);
      setPhase("debrief");
    } catch (error) {
      if (version !== requestVersion.current) return;
      setApiError(error instanceof Error ? error.message : "The debrief could not be generated. Please try again.");
    } finally {
      if (version === requestVersion.current) setBusy(false);
    }
  };

  const reset = () => {
    recordTransition.current?.skipTransition();
    recordTransition.current = null;
    document.documentElement.classList.remove("record-handoff");
    ++requestVersion.current;
    request.current?.abort();
    turn.current = null;
    voice.stopAll();
    setBusy(false);
    followTranscript.current = true;
    setMessageArrival(null);
    setPhase("library"); setCaseData(null); setMessages([]); setQuestion(""); setPendingQuestion("");
    setDifferentials(Array.from({ length: 3 }, () => ({ diagnosis: "", evidence: "" })));
    setRevision(""); setFindings([]); setSelectedTests([]); setResults([]);
    setNote(""); setFinalDiagnosis(""); setManagement(""); setReviewedDecision({ note: "", finalDiagnosis: "", management: "" });
    setFeedback(null); setApiError("");
  };

  const startCase = async (id: string) => {
    const opensFromLibrary = phase === "library";
    reset();
    const { version, signal } = beginRequest();
    setBusy(true);
    try {
      const data = await apiRequest<CaseData>(`/api/case?id=${encodeURIComponent(id)}`, undefined, signal);
      if (version !== requestVersion.current) return;
      if (data?.id !== id || !data.attemptId || !Array.isArray(data.suggestedQuestions)) throw new Error("Invalid case response");
      const openCase = () => {
        // A skipped transition still runs its callback; never revive an abandoned attempt.
        if (version !== requestVersion.current) return;
        setCaseData(data);
        setMessages([{ role: "owner", text: data.openingStatement, messageId: data.openingMessageId }]);
        setPhase("history");
      };
      const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (opensFromLibrary && !reducedMotion && typeof document.startViewTransition === "function") {
        const root = document.documentElement;
        root.classList.add("record-handoff");
        try {
          // The browser must capture the committed React DOM, not a batched update.
          const transition = document.startViewTransition(() => flushSync(openCase));
          recordTransition.current = transition;
          const cleanUp = () => {
            if (recordTransition.current !== transition) return;
            recordTransition.current = null;
            root.classList.remove("record-handoff");
          };
          // Duplicate names or a hidden tab may skip the visual effect; opening still succeeds.
          void transition.ready.catch(() => {});
          void transition.finished.then(cleanUp, cleanUp);
          await transition.updateCallbackDone;
        } catch {
          root.classList.remove("record-handoff");
          recordTransition.current = null;
          openCase();
        }
      } else openCase();
    } catch {
      if (version === requestVersion.current) setApiError("This case could not be loaded. Try again.");
    } finally {
      if (version === requestVersion.current) setBusy(false);
    }
  };

  const score = feedback?.score ?? emptyScore;
  const state = { phase, messages, differentials, revision, findings, selectedTests, results, note, finalDiagnosis, management, feedback };
  const selectedCase = cases.find((item) => item.id === selectedCaseId) ?? cases[0];

  if (!cases.length) return <div className="prototype-root">
    <header className="topbar"><Logo /></header>
    <main className="loading-page">
      {catalogLoading ? <p role="status">Loading case library…</p> : <>
        <p role={apiError ? "alert" : "status"}>{apiError || "There are no cases available."}</p>
        <button className="text-button" type="button" onClick={() => {
          setApiError("");
          setCatalogLoading(true);
          setCatalogRequest((current) => current + 1);
        }}>Reload case library</button>
      </>}
    </main>
  </div>;

  let content: React.ReactNode;
  if (phase === "history" && caseData) {
    content = <OwnerConversation patient={caseData} messages={messages} pendingQuestion={pendingQuestion} question={question} busy={busy} arrival={messageArrival} voice={voice} headingRef={mainHeadingRef} transcriptRef={conversationRef} onQuestion={setQuestion} onAsk={askOwner} onContinue={() => setPhase("differentials")} onArrivalEnd={() => setMessageArrival(null)} onFollowChange={(follow) => { followTranscript.current = follow; }} />;
  } else if (phase === "differentials") {
    content = <>
      <div className="section-heading"><h1 ref={mainHeadingRef} tabIndex={-1}>What could be going on?</h1></div>
      <DifferentialForm values={differentials} onChange={(index, field, value) => setDifferentials((previous) => previous.map((item, itemIndex) => itemIndex === index ? { ...item, [field]: value } : item))} />
      <div className="stage-footer"><WorkflowAction caption="Back to" label="History" aria-label="← Back to history" tone="secondary" direction="back" disabled={busy} onClick={() => setPhase("history")} /><WorkflowAction caption="Submit & view" label="Examination" aria-label="Submit & view examination" disabled={busy} onClick={showExamination} /></div>
    </>;
  } else if (phase === "examination") {
    content = <>
      <div className="section-heading"><h1 ref={mainHeadingRef} tabIndex={-1}>Physical examination</h1></div>
      <div className="exam-roadmap route-horizontal">{findings.map((finding, index) => <div className="road-stop" key={finding.label}><span className="road-node" aria-hidden="true">{String(index + 1).padStart(2, "0")}</span><div className="road-copy"><h3>{finding.label}</h3><strong>{finding.title}</strong><p>{finding.description}</p></div></div>)}</div>
      <label className="field-block">How does the examination change your reasoning?<textarea maxLength={DECISION_LIMIT} value={revision} onChange={(event) => setRevision(event.target.value)} rows={5} /></label>
      <div className="stage-footer"><WorkflowAction caption="Back to" label="Differentials" aria-label="← Back to differentials" tone="secondary" direction="back" onClick={() => setPhase("differentials")} /><WorkflowAction caption="Choose" label="Investigations" aria-label="Choose investigations" onClick={() => setPhase("investigations")} /></div>
    </>;
  } else if (phase === "investigations" && caseData) {
    content = <>
      <div className="section-heading"><h1 ref={mainHeadingRef} tabIndex={-1}>Investigations & clinical decision</h1></div>
      <InvestigationWorkspace patientName={caseData.name} investigations={caseData.investigations} selected={selectedTests} results={results} busy={busy}
        onToggle={(id) => setSelectedTests((previous) => previous.includes(id) ? previous.filter((item) => item !== id) : [...previous, id])}
        onClear={() => setSelectedTests([])} onRequest={showResults} />
      <div className="decision-fields decision-sheet"><h2>Clinical decision</h2><div className="decision-sheet-body"><section className="decision-line"><span className="decision-index" aria-hidden="true">01</span><label className="field-block"><span>Patient summary / clinical note</span><textarea maxLength={DECISION_LIMIT} disabled={busy} value={note} onChange={(event) => setNote(event.target.value)} rows={4} /></label></section><section className="decision-line"><span className="decision-index" aria-hidden="true">02</span><label className="field-block"><span>Preferred diagnosis</span><input maxLength={DECISION_LIMIT} disabled={busy} value={finalDiagnosis} onChange={(event) => setFinalDiagnosis(event.target.value)} /></label></section><section className="decision-line"><span className="decision-index" aria-hidden="true">03</span><label className="field-block"><span>Management decision</span><textarea maxLength={DECISION_LIMIT} disabled={busy} value={management} onChange={(event) => setManagement(event.target.value)} rows={3} /></label></section></div></div>
      <div className="stage-footer clinical-navigation"><WorkflowAction caption="Back to" label="Examination" aria-label="Back to examination" tone="secondary" direction="back" disabled={busy} onClick={() => setPhase("examination")} /><WorkflowAction caption="Finish" label="Case" aria-label="Finish case" disabled={busy} onClick={showDebrief} /></div>
    </>;
  } else {
    content = <>
      <div className="section-heading review-heading"><h1 ref={mainHeadingRef} tabIndex={-1}>Review</h1><span className="review-complete"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="1.6" /><path d="m8 12 2.5 2.5L16 9" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>Consultation complete</span></div>
      <div className="score-card"><div><span className="eyebrow">PRACTICE CHECKLIST</span><strong>{score.total}<small> / {score.max}</small></strong></div><div className="score-bars">{score.indicators.map((indicator) => <span className={indicator.met ? "met" : ""} key={indicator.label} />)}</div></div>
      <div className="debrief-grid"><div className="debrief-card"><span className="eyebrow">WHAT YOU COVERED</span><CoverageAnalysis score={score} /></div><div className="debrief-card"><span className="eyebrow">CASE TEACHING POINT</span><h2>Connect the pattern</h2><p>{feedback?.teachingPoint}</p><p>{feedback?.teachingCaveat}</p></div></div>
      {feedback && <div className="ai-feedback"><span className="eyebrow">AI COMMENT</span><p>{feedback.personalizedFeedback}</p></div>}
      <div className="your-work"><span className="eyebrow">YOUR DECISION</span><p><strong>Preferred diagnosis:</strong> {reviewedDecision.finalDiagnosis || "Not recorded"}</p><p><strong>Clinical note:</strong> {reviewedDecision.note || "Not recorded"}</p><p><strong>Management:</strong> {reviewedDecision.management || "Not recorded"}</p></div>
      <div className="stage-footer"><WorkflowAction caption="Review" label="Decision" aria-label="← Review decision" tone="secondary" direction="back" onClick={() => setPhase("investigations")} /><WorkflowAction caption="Try the case" label="Again" aria-label="Try the case again" onClick={() => caseData && startCase(caseData.id)} /></div>
    </>;
  }

  const progress = <ProgressPanel phase={phase} />;
  const contentWithError = <div className="stage-content" key={phase}>{apiError && <div className="api-error" role="alert">{apiError}</div>}{content}{showDiagnostics && <PrototypeState state={state} />}</div>;
  const patient = caseData ? <PatientContext caseData={caseData} /> : null;

  return <div className="prototype-root">
    <header className="topbar ivory-header"><Logo />{phase !== "library" && <WorkflowAction caption="Back to" label="Main page" aria-label="← Main page" tone="secondary" direction="back" onClick={reset} />}</header>

    {phase === "library" ? <main className="library-page dossier-page game-story theme-ivory">
      <div className="library-artwork" aria-hidden="true"><img src="/illustrations/library-clinic.webp" alt="" width="1536" height="1024" fetchPriority="high" /></div>
                  <div className="dossier-intro"><div><h1 ref={mainHeadingRef} tabIndex={-1}>Case library<span className="library-count">{cases.length} cases</span></h1><p>Select a fictional case and work through the consultation in stages.</p></div></div>
                  {apiError && <div className="api-error" role="alert">{apiError}</div>}
                  <div className="dossier-layout"><aside className="case-index" aria-label="Patient index">
        <div className="case-dossier-strip focus-browse" onPointerEnter={syncCaseStrip} onFocusCapture={syncCaseStrip}><span className="case-dossier-strip-label">SELECT A CASE</span><button className="case-strip-arrow" data-direction="previous" type="button" aria-label="Previous cases" disabled={!caseStripBounds.left} onClick={() => moveCaseStrip(-1)}><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m12 4-6 6 6 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" /></svg></button><div className="case-dossier-tabs" aria-label="Choose a case" ref={caseStripRef} onScroll={animateCaseStrip}>{cases.map((item, index) => <button className={`case-dossier-tab ${item.id === selectedCase.id ? "active" : ""}`} type="button" key={item.id} aria-pressed={item.id === selectedCase.id} disabled={busy} onClick={() => setSelectedCaseId(item.id)} aria-label={`${String(index + 1).padStart(2, "0")} ${item.name}`}><span className="case-index-number">{String(index + 1).padStart(2, "0")}</span><span>{item.name}<small>{item.species} · {item.ageYears} years</small></span><span className="case-index-chevron" aria-hidden="true">›</span></button>)}</div><button className="case-strip-arrow" data-direction="next" type="button" aria-label="Next cases" disabled={!caseStripBounds.right} onClick={() => moveCaseStrip(1)}><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m8 4 6 6-6 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" /></svg></button></div>

                    </aside><section className="case-dossier" aria-label="Selected case dossier"><div className="case-dossier-content" key={selectedCase.id}>
                      <div className="case-record-heading record-signature">
                        <div className="patient-title"><h2>{selectedCase.name}</h2><div className="patient-monogram" aria-hidden="true">{selectedCase.name[0]}</div></div>
                        <p className="case-dossier-patient">{selectedCase.ageYears}-year-old {selectedCase.sex.toLowerCase().replace("female, spayed", "spayed female")} {selectedCase.breed.toLowerCase()}</p>
                      </div>
                      <div className="case-record-body"><div className="case-dossier-opening dialogue-message"><div className="dialogue-speaker"><span className="dialogue-avatar" aria-hidden="true">O</span><span className="dialogue-name">{selectedCase.name}’s owner</span></div>
        <p className="owner-opening-text bubble-once-anchored" onAnimationEnd={(event) => { if (event.target === event.currentTarget) event.currentTarget.style.animation = "none"; }}>“{selectedCase.openingStatement.replace(/^['“]|['”]$/g, "")}”</p>


        </div>
                          <dl className="case-dossier-details">
            <div className="case-concern concern-annotation"><dt>Presenting concern</dt><dd>{selectedCase.presentingConcern}</dd></div>
            </dl>
                          <div className="case-dossier-action">
                            <WorkflowAction caption={busy ? undefined : "Begin"} label={busy ? "Opening…" : "Consultation"} disabled={busy} aria-busy={busy} aria-label={`Start consultation with ${selectedCase.name}`} onClick={() => startCase(selectedCase.id)} />

                </div><p className="content-caveat">Fictional, unreviewed cases for practice. Questions and written work are sent to the course AI service for responses and feedback.</p><details className="dossier-guide"><summary>Consultation steps</summary><ol><li><span>01</span>Ask the owner</li><li><span>02</span>List differentials</li><li><span>03</span>Review examination</li><li><span>04</span>Choose investigations</li><li><span>05</span>Review feedback</li></ol></details></div>

                    </div>
                  </section></div>
                </main> : <ClinicalWorkspace mainClassName={phase === "investigations" ? "investigation-page" : ""} progress={progress} content={contentWithError} patient={patient} />}



  </div>;
}
