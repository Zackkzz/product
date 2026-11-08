import { useId, type RefObject } from "react";
import { QUESTION_LIMIT, type CaseData, type Message } from "../contracts";
import type { useLocalVoice } from "../use-local-voice";
import { WorkflowAction } from "./workflow-action";

type Props = {
  patient: CaseData;
  messages: Message[];
  pendingQuestion: string;
  question: string;
  busy: boolean;
  arrival: number | null;
  voice: ReturnType<typeof useLocalVoice>;
  headingRef: RefObject<HTMLHeadingElement | null>;
  transcriptRef: RefObject<HTMLDivElement | null>;
  onQuestion: (value: string) => void;
  onAsk: (text: string) => void;
  onContinue: () => void;
  onArrivalEnd: () => void;
  onFollowChange: (follow: boolean) => void;
};

function Speaker() {
  return <svg viewBox="0 0 20 20" width="16" height="16" fill="none" aria-hidden="true"><path d="M9 4 5 7H2v6h3l4 3V4Zm4 3a5 5 0 0 1 0 6m3-9a9 9 0 0 1 0 12" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" strokeLinecap="round" /></svg>;
}

/** Keep pending dialogue in the transcript without crediting it as a successful exchange. */
export function OwnerConversation({ patient, messages, pendingQuestion, question, busy, arrival, voice, headingRef, transcriptRef, onQuestion, onAsk, onContinue, onArrivalEnd, onFollowChange }: Props) {
  const hint = useId();
  const questionHint = useId();
  const voiceEnabled = patient.voiceEnabled !== false;
  const questions = messages.filter((item) => item.role === "student").map((item) => item.text);
  const blocked = busy || voice.listening || voice.transcribing || voice.starting;
  return <div className="owner-channel-stage" onFocusCapture={(event) => { transcriptRef.current = event.currentTarget.querySelector(".conversation"); }} onPointerEnter={(event) => { transcriptRef.current = event.currentTarget.querySelector(".conversation"); }}>
    <div className="section-heading"><h1 ref={headingRef} tabIndex={-1}>Talk with {patient.name}’s owner</h1></div>
    <div className="owner-channel-window">
      <header className="owner-channel-header"><div><span className="channel-participant-avatar" aria-hidden="true">O</span><h2>{patient.name}’s owner</h2></div>{voiceEnabled && <button className="owner-audio-button audio-mute" type="button" onClick={voice.toggleMute} aria-pressed={voice.muted}>{voice.muted ? "Unmute owner audio" : "Mute owner audio"}</button>}</header>
      <div className="owner-channel-body">
        <div className="conversation" ref={transcriptRef} onScroll={(event) => { const node = event.currentTarget; onFollowChange(node.scrollHeight - node.clientHeight - node.scrollTop < 64); }} aria-label="Owner conversation" tabIndex={0} role="log" aria-live="polite">
          {messages.map((message, index) => <div className={`message ${message.role}${arrival !== null && index >= arrival ? " message-arriving" : ""}`} key={`${index}-${message.role}`} onAnimationEnd={(event) => { if (event.target === event.currentTarget && index === messages.length - 1) onArrivalEnd(); }}>
            <span className="message-avatar" aria-hidden="true">{message.role === "owner" ? "O" : "Y"}</span><div><small>{message.role === "owner" ? `${patient.name}’s owner` : "You"}{message.source === "scx" ? " · AI owner" : ""}</small><p>{message.text}</p>
              {voiceEnabled && message.role === "owner" && message.messageId && <button type="button" className="owner-audio-button" disabled={voice.muted || voice.listening || voice.transcribing || voice.starting} onClick={() => voice.play(patient.id, message.messageId!, patient.attemptId)} aria-label={`${voice.playback?.id === message.messageId ? "Stop" : "Play"} owner reply ${index + 1}`} aria-busy={voice.playback?.id === message.messageId && voice.playback.loading}><Speaker />{voice.playback?.id === message.messageId ? voice.playback.loading ? "Cancel audio" : "Stop" : "Play"}</button>}
            </div>
          </div>)}
          {pendingQuestion && <div className="message student pending-student"><span className="message-avatar" aria-hidden="true">Y</span><div><small>You</small><p>{pendingQuestion}</p></div></div>}
          <div className="owner-thinking-status" role="status">{busy && pendingQuestion && <div className="message owner owner-thinking"><span className="message-avatar" aria-hidden="true">O</span><div><small>{patient.name}’s owner</small><p><svg className="owner-thinking-spinner" width="18" height="18" viewBox="0 0 20 20" fill="none" aria-hidden="true"><circle cx="10" cy="10" r="7" stroke="currentColor" strokeOpacity=".2" strokeWidth="2" /><path d="M10 3a7 7 0 0 1 7 7" stroke="currentColor" strokeWidth="2" strokeLinecap="round" /></svg><span>Thinking…</span></p></div></div>}</div>
        </div>
        <section className="channel-prompts" aria-label="Suggested questions"><h3>Suggested questions</h3><span className="visually-hidden" id={hint}>Already asked. Select to ask the owner again.</span><div className="suggestions">{patient.suggestedQuestions.map((prompt) => {
          const asked = questions.some((item) => item.trim().toLowerCase() === prompt.trim().toLowerCase());
          return <button className={asked ? "question-asked" : undefined} key={prompt} disabled={blocked} aria-describedby={asked ? hint : undefined} title={asked ? "Already asked · Ask again" : undefined} onClick={() => onAsk(prompt)}><span>{prompt}</span><svg className="question-receipt" width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="m3.5 8 3 3 6-6" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg></button>;
        })}</div></section>
        <div className="channel-composer"><form className="chat-compose" onSubmit={(event) => { event.preventDefault(); onAsk(question); }}><div className="chat-input-shell"><input maxLength={QUESTION_LIMIT} aria-describedby={questionHint} placeholder="Ask a question…" value={question} onChange={(event) => onQuestion(event.target.value)} aria-label={`Question for ${patient.name}'s owner`} />{voiceEnabled && <button className={`voice-button ${voice.listening ? "listening" : ""}`} type="button" onClick={voice.toggleRecording} disabled={busy || voice.transcribing || voice.starting} aria-label={voice.listening ? "Stop voice input" : "Speak your question"} aria-pressed={voice.listening} title={voice.listening ? "Stop voice input" : "Speak your question"}><img src="/icons/composer-microphone.svg" width="20" height="20" alt="" aria-hidden="true" /></button>}</div><button className="send-button" type="submit" disabled={!question.trim() || question.length > QUESTION_LIMIT || blocked} aria-label={busy ? "Sending question" : "Send question"} aria-busy={busy}>{busy ? <span className="send-progress" aria-hidden="true" /> : <img src="/icons/composer-send.svg" width="22" height="22" alt="" aria-hidden="true" />}</button></form>
          {voice.listening && <div className="voice-status" role="status"><span />Listening…</div>}{(voice.transcribing || voice.starting) && <div className="voice-status" role="status">{voice.transcribing ? "Transcribing…" : "Opening microphone…"}</div>}{voice.error && <div className="voice-error" role="alert">{voice.error}</div>}
          <small id={questionHint} className={question.length >= QUESTION_LIMIT ? "voice-error" : "visually-hidden"}>
            Questions can have up to {QUESTION_LIMIT} characters.
          </small>
        </div>
      </div>
    </div>
    <div className="stage-footer"><span>{questions.length} question{questions.length === 1 ? "" : "s"} asked</span><WorkflowAction caption="Continue to" label="Differentials" aria-label="Continue to differentials" onClick={onContinue} /></div>
  </div>;
}
