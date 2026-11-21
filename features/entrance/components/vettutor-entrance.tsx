import Link from "next/link";

function ForwardArrow() {
  return <svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M4 12h15m-6-6 6 6-6 6" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></svg>;
}

/** The public entrance is independent of the case API, so case-service failures cannot hide it. */
export function VetTutorEntrance() {
  return (
    <div className="entrance">
      <a className="entrance-skip" href="#entrance-heading">Skip to main content</a>
      <div className="entrance-stage">
        <div className="entrance-background" aria-hidden="true">
          <img src="/illustrations/entrance-clinic.webp" alt="" width="1536" height="1024" fetchPriority="high" />
        </div>
        <header className="entrance-header">
          <Link className="entrance-logo" href="/" aria-label="VetTutor home">
            <svg aria-hidden="true" width="30" height="30" viewBox="0 0 32 32" fill="none"><path d="M12 3h8v9h9v8h-9v9h-8v-9H3v-8h9V3Z" stroke="currentColor" strokeWidth="2.3" strokeLinejoin="round" /></svg>
            <span>VetTutor</span>
          </Link>
          <nav aria-label="Main navigation"><a href="#how-it-works">How it works</a><Link href="/prototype">Case library</Link></nav>
        </header>
        <main className="entrance-intro">
          <h1 id="entrance-heading" tabIndex={-1}>Practise the conversation.<span>Care for the patient.</span></h1>
          <p>Interview an owner. Build your reasoning. Reflect on your decisions.</p>
          <Link className="entrance-action" href="/prototype">Explore cases<ForwardArrow /></Link>
        </main>
        <div className="entrance-sequence">
          <span className="entrance-case-count">20 fictional cases</span>
          <a href="#how-it-works" aria-label="How consultation practice works">{["History", "Differentials", "Examination", "Investigations", "Reflection"].map(stage=><span className="entrance-stage-name" key={stage}>{stage}</span>)}</a>
          <small>Illustrative teaching content. Not clinically reviewed.</small>
        </div>
      </div>
      <section className="entrance-guide" id="how-it-works" aria-labelledby="entrance-guide-heading">
        <div className="entrance-guide-intro"><h2 id="entrance-guide-heading">One case.<br />A whole consultation.</h2><p>Take the time to ask, reason and reflect. Findings are revealed as you progress through the case.</p></div>
        <dl className="entrance-guide-steps">
          <div><dt>Start with a conversation</dt><dd>Choose a fictional patient and ask the owner about their concerns. Type a question, or use voice input and review it before sending.</dd></div>
          <div><dt>Follow your reasoning</dt><dd>Record differentials, review examination findings and choose investigations before making your clinical decision.</dd></div>
          <div><dt>Make room for reflection</dt><dd>Review formative feedback alongside your own reasoning, then return to the library to explore another case.</dd></div>
        </dl>
        <div className="entrance-guide-close"><p>Fictional, unreviewed teaching content.<br />Questions and written work are sent to the course AI service. Microphone audio is processed by VetTutor’s voice service.</p><Link className="entrance-action" href="/prototype">Explore cases<ForwardArrow /></Link></div>
      </section>
    </div>
  );
}
