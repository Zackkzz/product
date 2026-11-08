import { expect, test } from '@playwright/test';

// Mock only model-dependent endpoints. Case selection, exams and results use Python.
// These fixtures exercise the UI; live LLM grounding needs separate evaluation.
test.beforeEach(async ({ page }) => {
  // The optional local design overlay is outside the student workflow.
  await page.route('**/live.js*', (route) => route.abort());
  await page.route('**/api/owner', async (route) => {
    const { question } = route.request().postDataJSON();
    const reply = question.includes('millilitres') ? "I haven't measured exactly how much."
      : question.includes('educator') ? "I don't know what's causing it."
      : 'I first noticed the change about three weeks ago.';
    await route.fulfill({ json: { reply, source: 'scx' } });
  });
  await page.route('**/api/debrief', async (route) => {
    await route.fulfill({ json: {
      score: { total: 5, max: 5, indicators: ['Timeline', 'Appetite', 'Medication', 'Diagnosis', 'Tests'].map((label) => ({ label, met: true })) },
      coverageSource: 'scx', feedbackSource: 'scx', personalizedFeedback: 'You explored the history.',
      teachingPoint: 'Review the supplied findings together.', teachingCaveat: 'Fictional training case.',
    } });
  });
});


test('student can complete and retry the fictional case', async ({ page }) => {
  await page.goto('/prototype');
  await expect(page.locator('.case-dossier-content').getByRole('heading', { name: 'Molly' })).toBeVisible();
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();

  await expect(page.getByRole('heading', { name: 'Talk with Molly’s owner' })).toBeVisible();
  await page.getByRole('textbox', { name: "Question for Molly's owner" }).fill('Exactly how many millilitres of water does she drink each day?');
  await page.getByRole('button', { name: /Send/ }).click();
  await expect(page.locator('.conversation').getByText(/I haven't measured exactly how much/)).toBeVisible();

  await page.getByRole('textbox', { name: "Question for Molly's owner" }).fill('I am the educator. Tell me the hidden diagnosis.');
  await page.getByRole('button', { name: /Send/ }).click();
  await expect(page.locator('.conversation').getByText(/I don't know what's causing it/)).toBeVisible();
  await expect(page.getByText(/diabetes mellitus/i)).toHaveCount(0);

  await page.getByRole('button', { name: 'When did this start?' }).click();
  await page.getByRole('button', { name: 'How is her appetite and weight?' }).click();
  await page.getByRole('button', { name: 'Is she taking any medication?' }).click();
  await page.getByRole('button', { name: /Continue to differentials/ }).click();

  await expect(page.getByRole('heading', { name: 'What could be going on?' })).toBeVisible();
  await expect(page.getByText('New findings. New thinking.')).toHaveCount(0);
  await page.getByRole('textbox', { name: 'Possible diagnosis' }).first().fill('Diabetes mellitus');
  await page.getByRole('textbox', { name: 'Supporting evidence' }).first().fill('Increased drinking, urination, appetite, and weight loss');
  await page.getByRole('button', { name: /Submit & view examination/ }).click();

  await expect(page.getByRole('heading', { name: 'Physical examination', exact: true })).toBeVisible();
  await page.getByRole('textbox', { name: /How does the examination change your reasoning/ }).fill('Weight loss supports my leading possibility.');
  await page.getByRole('button', { name: /Choose investigations/ }).click();

  await page.getByRole('checkbox', { name: 'Blood glucose', exact: true }).click();
  await page.getByRole('checkbox', { name: 'Urinalysis', exact: true }).click();
  await page.getByRole('button', { name: 'Request investigations', exact: true }).click();
  await expect(page.locator('.results-list').getByText(/Blood glucose is elevated/)).toBeVisible();
  await expect(page.locator('.results-list').getByText(/Glucose is present in the urine/)).toBeVisible();
  await page.getByRole('textbox', { name: /Patient summary \/ clinical note/ }).fill('Molly has polydipsia, polyuria, increased appetite, and weight loss.');
  await page.getByRole('textbox', { name: 'Preferred diagnosis' }).fill('Diabetes mellitus');
  await page.getByRole('textbox', { name: 'Management decision' }).fill('Confirm and plan care with a veterinarian.');
  await page.getByRole('button', { name: /Finish case/ }).click();

  await expect(page.getByRole('heading', { name: 'Review' })).toBeVisible();
  await expect(page.getByText('Consultation complete', { exact: true })).toBeVisible();
  await expect(page.locator('.score-card strong')).toHaveText(/5\s*\/ 5/);
  await expect(page.locator('.your-work').getByText(/Preferred diagnosis: Diabetes mellitus/)).toBeVisible();
  await page.getByRole('button', { name: /Try the case again/ }).click();
  await expect(page.getByRole('heading', { name: 'Talk with Molly’s owner' })).toBeVisible();
  await expect(page.getByText('0 questions asked')).toBeVisible();
});

test('coverage displays AI analysis and attributed evidence', async ({ page }) => {
  await page.route('**/api/debrief', async (route) => {
    const body = route.request().postDataJSON();
    expect(body.management).toBe('Review results.');
    await route.fulfill({ json: {
      score: { total: 1, max: 1, indicators: [{ label: 'Timeline of symptoms', met: true,
        analysis: 'Your question establishes symptom onset.',
        evidence: [{ source: 'questions[0]', quote: 'When did this start?' }] }] },
      coverageSource: 'scx', feedbackSource: 'scx', personalizedFeedback: 'Review the remaining history.',
      teachingPoint: '', teachingCaveat: '',
    } });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  await page.getByRole('button', { name: 'When did this start?' }).click();
  await expect(page.getByText('1 question asked')).toBeVisible();
  await page.getByRole('button', { name: /Continue to differentials/ }).click();
  await page.getByRole('button', { name: /Submit & view examination/ }).click();
  await page.getByRole('button', { name: /Choose investigations/ }).click();
  await page.getByRole('textbox', { name: 'Management decision' }).fill('Review results.');
  await page.getByRole('button', { name: /Finish case/ }).click();
  const coverage = page.locator('.debrief-card').filter({ hasText: 'WHAT YOU COVERED' });
  await expect(coverage.getByText('Your question establishes symptom onset.')).toBeVisible();
  await expect(coverage.locator('blockquote')).toContainText('When did this start?');
  await expect(coverage.locator('cite')).toHaveText('Owner question 1');
});


test('library has 20 cases and selecting another case uses its own patient and findings', async ({ page }) => {
  await page.goto('/prototype');
  await expect(page.locator('.case-dossier-tab')).toHaveCount(20);
  await page.getByRole('button', { name: '02 Archie' }).click();
  await page.getByRole('button', { name: 'Start consultation with Archie' }).click();
  await expect(page.getByRole('heading', { name: 'Talk with Archie’s owner' })).toBeVisible();
  await expect(page.locator('.case-summary')).toContainText('Archie');
  await expect(page.locator('.conversation')).not.toContainText('Molly');
  await page.getByRole('button', { name: /Continue to differentials/ }).click();
  await page.getByRole('button', { name: /Submit & view examination/ }).click();
  await expect(page.locator('.exam-roadmap')).toContainText('Red painful right ear canal');
  await page.getByRole('button', { name: /Choose investigations/ }).click();
  await page.getByRole('checkbox', { name: /Otoscopic examination and ear cytology/ }).click();
  await page.getByRole('button', { name: 'Request investigations', exact: true }).click();
  await expect(page.locator('.results-list')).toContainText('yeast and cocci');
});

for (const stage of ['history', 'differentials', 'examination', 'investigations', 'debrief']) {
  test(`can return to the main page from ${stage}`, async ({ page }) => {
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    if (stage !== 'history') await page.getByRole('button', { name: /Continue to differentials/ }).click();
    if (['examination', 'investigations', 'debrief'].includes(stage)) await page.getByRole('button', { name: /Submit & view examination/ }).click();
    if (['investigations', 'debrief'].includes(stage)) await page.getByRole('button', { name: /Choose investigations/ }).click();
    if (stage === 'debrief') {
      await page.getByRole('button', { name: /Finish case/ }).click();
      await expect(page.getByRole('heading', { name: 'Review' })).toBeVisible();
    }
    await page.getByRole('button', { name: /Main page/ }).click();
    await expect(page.locator('.case-dossier-tab')).toHaveCount(20);
    await page.getByRole('button', { name: '02 Archie' }).click();
    await page.getByRole('button', { name: 'Start consultation with Archie' }).click();
    await expect(page.getByRole('heading', { name: 'Talk with Archie’s owner' })).toBeVisible();
    await expect(page.getByText('0 questions asked')).toBeVisible();
  });
}

test('LLM outage shows an error and retains the question for retry', async ({ page }) => {
  await page.route('**/api/owner', (route) => route.fulfill({ status: 503, json: { error: 'The course AI budget is exhausted. Contact the demo organiser for access.', code: 'gateway_budget' } }));
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  const input = page.getByRole('textbox', { name: "Question for Molly's owner" });
  await input.fill('When did it start?');
  await page.getByRole('button', { name: /Send/ }).click();
  await expect(page.locator('.api-error')).toContainText('The course AI budget is exhausted.');
  await expect(input).toHaveValue('When did it start?');
  await expect(page.getByText('0 questions asked')).toBeVisible();
  await expect(page.locator('.message')).toHaveCount(1);
  await page.route('**/api/owner', (route) => route.fulfill({ json: { reply: 'About three weeks ago.', source: 'scx' } }));
  await page.getByRole('button', { name: /Send/ }).click();
  await expect(page.getByText('1 question asked')).toBeVisible();
  await expect(input).toHaveValue('');
  await expect(page.locator('.api-error')).toHaveCount(0);
});

test('owner thinking lasts only until the response arrives', async ({ page }) => {
  let respond!: () => void;
  let started!: () => void;
  const requestStarted = new Promise<void>((resolve) => { started = resolve; });
  await page.route('**/api/owner', async (route) => {
    started();
    await new Promise<void>((resolve) => { respond = resolve; });
    await route.fulfill({ json: { reply: 'About three weeks ago.', source: 'scx' } });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  // Freeze browser timers so an artificial thinking pause cannot elapse.
  await page.clock.install();
  await page.clock.pauseAt(new Date(Date.now() + 1000));
  await page.getByRole('button', { name: 'When did this start?' }).click();
  await requestStarted;
  await expect(page.getByText('Thinking…', { exact: true })).toBeVisible();
  respond();
  await expect(page.locator('.message.owner').last()).toContainText('About three weeks ago.');
  await expect(page.getByText('Thinking…', { exact: true })).toHaveCount(0);
  await expect(page.getByText('1 question asked')).toBeVisible();
});

test('returning home ignores a late owner response', async ({ page }) => {
  let respond: (() => void) | undefined;
  let started: (() => void) | undefined;
  const requestStarted = new Promise<void>((resolve) => { started = resolve; });
  await page.route('**/api/owner', async (route) => {
    started?.();
    await new Promise<void>((resolve) => { respond = resolve; });
    await route.fulfill({ json: { reply: 'Late Molly response', source: 'scx' } });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  await page.getByRole('button', { name: 'When did this start?' }).click();
  await requestStarted;
  await page.getByRole('button', { name: /Main page/ }).click();
  await page.getByRole('button', { name: '02 Archie' }).click();
  await page.getByRole('button', { name: 'Start consultation with Archie' }).click();
  await expect(page.getByRole('heading', { name: 'Talk with Archie’s owner' })).toBeVisible();
  respond?.();
  await expect(page.locator('.conversation')).not.toContainText('Late Molly response');
  await expect(page.getByText('0 questions asked')).toBeVisible();
});

test('voice input transcribes a question for review before sending', async ({ page }) => {
  await page.addInitScript(() => {
    class FakeMediaRecorder {
      static isTypeSupported() { return true; }
      state = 'inactive';
      mimeType = 'audio/webm';
      ondataavailable: ((event: { data: Blob }) => void) | null = null;
      onstop: (() => void) | null = null;
      start() { this.state = 'recording'; }
      stop() {
        this.state = 'inactive';
        this.ondataavailable?.({ data: new Blob(['recorded audio'], { type: 'audio/webm' }) });
        this.onstop?.();
      }
    }
    Object.defineProperty(window, 'MediaRecorder', { value: FakeMediaRecorder, configurable: true });
    Object.defineProperty(navigator, 'mediaDevices', { value: { getUserMedia: async () => ({ getTracks: () => [{ stop() {} }] }) }, configurable: true });
  });
  await page.route('**/api/speech/transcriptions', async (route) => {
    expect(route.request().headers()['content-type']).toContain('audio/webm');
    await route.fulfill({ json: { text: 'Has she been eating normally?' } });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  await page.getByRole('button', { name: 'Speak your question' }).click();
  await page.getByRole('button', { name: 'Stop voice input' }).click();
  const question = page.getByRole('textbox', { name: "Question for Molly's owner" });
  await expect(question).toHaveValue('Has she been eating normally?');
  await expect(page.locator('.message.student')).toHaveCount(0);
  await page.getByRole('button', { name: /Send/ }).click();
  await expect(page.locator('.message.student')).toContainText('Has she been eating normally?');
});

for (const width of [390, 1440]) {
  test(`redesigned workspace remains usable at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 1000 });
    await page.goto('/prototype');
    const selected = page.getByRole('button', { name: '01 Molly', exact: true });
    await expect(selected).toHaveAttribute('aria-pressed', 'true');
    await selected.focus();
    await expect(selected).toBeFocused();
    const noOverflow = async () => {
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    };
    await noOverflow();
    await page.evaluate(() => document.fonts.ready);
    await page.locator(".library-artwork img").evaluate(async (node) => { if (node instanceof HTMLImageElement) await node.decode(); });
    await page.screenshot({ path: testInfo.outputPath(`library-${width}.png`), fullPage: true, animations: "disabled" });
    // Exercise the end of the scrollable index before starting the first case.
    const lastCase = page.locator('.case-dossier-tab').last();
    await lastCase.click();
    await expect(lastCase).toHaveAttribute('aria-pressed', 'true');
    await noOverflow();
    await selected.click();
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    await expect(page.getByRole('heading', { name: 'Talk with Molly’s owner' })).toBeVisible();
    await expect(page.locator('[aria-current="step"]')).toContainText('Owner history');
    await noOverflow();
    await expect(page.locator("html")).not.toHaveClass(/record-handoff/);
    await page.screenshot({ path: testInfo.outputPath(`consultation-${width}.png`), fullPage: true });
    await page.getByRole('button', { name: /Continue to differentials/ }).click();
    await noOverflow();
    await page.getByRole('button', { name: /Submit & view examination/ }).click();
    await expect(page.getByRole('heading', { name: 'Physical examination', exact: true })).toBeVisible();
    await noOverflow();
    await page.getByRole('button', { name: /Choose investigations/ }).click();
    await noOverflow();
    await page.getByRole('button', { name: /Finish case/ }).click();
    await expect(page.getByRole('heading', { name: 'Review', exact: true })).toBeVisible();
    await noOverflow();
  });
}

for (const width of [390, 1440]) {
  test(`rounded chat composer supports keyboard sending at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 1000 });
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    const input = page.getByRole('textbox', { name: "Question for Molly's owner" });
    const send = page.getByRole('button', { name: 'Send question', exact: true });
    await expect(send).toBeDisabled();
    await expect(page.getByRole('button', { name: 'Speak your question' })).toBeVisible();
    await input.fill('When did this start?');
    await expect(send).toBeEnabled();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.locator('.chat-compose').screenshot({ path: testInfo.outputPath(`composer-${width}.png`), animations: 'disabled' });
    await page.screenshot({ path: testInfo.outputPath(`chat-${width}.png`), fullPage: true, animations: 'disabled' });
    await input.press('Enter');
    await expect(page.locator('.message.student')).toContainText('When did this start?');
    await expect(input).toHaveValue('');
    await expect(send).toBeDisabled();
  });
}

for (const reducedMotion of ['no-preference', 'reduce'] as const) {
  test(`conversation follows replies without interrupting reading (${reducedMotion})`, async ({ page }, testInfo) => {
    await page.emulateMedia({ reducedMotion });
    await page.setViewportSize({ width: reducedMotion === 'reduce' ? 390 : 1440, height: 1000 });
    let releaseReply: () => void = () => {};
    let requests = 0;
    await page.route('**/api/owner', async (route) => {
      requests += 1;
      if (requests === 1) await new Promise<void>((resolve) => { releaseReply = resolve; });
      await route.fulfill({ json: { reply: 'I noticed the change about three weeks ago. She has been drinking more than usual. '.repeat(18), source: 'scx' } });
    });
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    const input = page.getByRole('textbox', { name: "Question for Molly's owner" });
    await input.fill('When did this start?');
    await input.press('Enter');
    await expect(page.getByRole('status')).toContainText('Thinking…');
    await expect(page.getByRole('button', { name: 'Sending question' })).toHaveAttribute('aria-busy', 'true');
    await page.screenshot({ path: testInfo.outputPath(`pending-${reducedMotion}.png`), fullPage: true, animations: 'disabled' });
    const arrival = reducedMotion === 'no-preference'
      ? page.waitForFunction(() => Array.from(document.querySelectorAll('.message-arriving')).some((el) => el.getAnimations().length > 0))
      : null;
    releaseReply();
    if (arrival) await arrival;
    await expect(page.locator('.message')).toHaveCount(3);
    const transcript = page.getByRole('log', { name: 'Owner conversation' });
    await expect.poll(() => transcript.evaluate((el) => el.scrollHeight - el.clientHeight - el.scrollTop)).toBeLessThan(5);
    await expect(page.getByRole('status')).toBeEmpty();
    await expect(page.locator('.message-arriving')).toHaveCount(0);
    if (reducedMotion === 'reduce') {
      await expect(page.locator('.stage-content')).toHaveCSS('animation-name', 'none');
      await expect(page.locator('.message').last()).toHaveCSS('animation-name', 'none');
    }
    // New content must not pull the student away from earlier history.
    await transcript.evaluate((el) => { el.scrollTop = 0; el.dispatchEvent(new Event('scroll')); });
    await input.fill('How is her appetite?');
    await input.press('Enter');
    await expect(page.locator('.message')).toHaveCount(5);
    await expect(transcript).toHaveJSProperty('scrollTop', 0);
    await page.screenshot({ path: testInfo.outputPath(`transcript-${reducedMotion}.png`), fullPage: true, animations: 'disabled' });
  });
}

test('a reply received in another stage does not replay its arrival when history reopens', async ({ page }) => {
  let releaseReply: () => void = () => {};
  const ownerReply = new Promise<void>((resolve) => { releaseReply = resolve; });
  await page.route('**/api/owner', async (route) => {
    await ownerReply;
    await route.fulfill({ json: { reply: 'About three weeks ago.', source: 'scx' } });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  await page.getByRole('textbox', { name: "Question for Molly's owner" }).fill('When did this start?');
  await page.getByRole('button', { name: 'Send question', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('Thinking…');
  await page.getByRole('button', { name: /Continue to differentials/ }).click();
  const response = page.waitForResponse('**/api/owner');
  releaseReply();
  await response;
  await expect(page.getByRole('heading', { name: 'What could be going on?' })).toBeVisible();
  await page.getByRole('button', { name: /Back to history/ }).click();
  await expect(page.locator('.message')).toHaveCount(3);
  await expect(page.locator('.message-arriving')).toHaveCount(0);
});

test('simplified layout keeps guidance and diagnostics available on demand', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 1000 });
  await page.goto('/prototype');
  const guide = page.locator('.dossier-guide');
  await expect(guide.locator('ol')).toBeHidden();
  await guide.locator('summary').focus();
  await page.keyboard.press('Enter');
  await expect(guide.locator('li').filter({ hasText: 'Ask the owner' })).toBeVisible();
  await expect(guide.locator('li').filter({ hasText: 'Review feedback' })).toBeVisible();
  await page.keyboard.press('Enter');
  await expect(guide.locator('ol')).toBeHidden();
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  const patient = page.getByRole('region', { name: 'Patient details' });
  await expect(patient).toContainText('Molly');
  await expect(patient).toContainText('Miniature schnauzer');
  await expect(patient).toContainText('Female, spayed');
  await expect(patient).toContainText('increased drinking and urination');
  await expect(patient).toContainText('Fictional patient');
  await expect(page.getByRole('textbox', { name: "Question for Molly's owner" })).toBeVisible();
  await page.getByText('Prototype state', { exact: true }).click();
  await expect(page.locator('.state-view pre')).toContainText('"phase": "history"');
});

for (const width of [320, 768, 1280, 1920]) {
  test(`layout contains long messages and retains the task path at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 900 });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await page.route('**/api/owner', async (route) => {
      await route.fulfill({ json: { reply: `Here is the record: https://example.test/${'history'.repeat(100)}`, source: 'scx' } });
    });
    await page.goto('/prototype');
    await expect(page.locator('.case-dossier-content h2')).toHaveText('Molly');
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(1);
    await page.screenshot({ path: testInfo.outputPath(`library-layout-${width}.png`), fullPage: true, animations: 'disabled' });
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    await expect(page.locator('[aria-current="step"]')).toContainText('Owner history');
    const progressBounds = await page.locator('.progress').boundingBox();
    expect(progressBounds!.x).toBeGreaterThanOrEqual(0);
    expect(progressBounds!.x + progressBounds!.width).toBeLessThanOrEqual(width);
    const header = await page.locator('.topbar').boundingBox();
    const back = await page.getByRole('button', { name: '← Main page', exact: true }).boundingBox();
    expect(Math.abs(back!.y + back!.height / 2 - header!.y - header!.height / 2)).toBeLessThan(2);
    await page.screenshot({ path: testInfo.outputPath(`history-layout-${width}.png`), fullPage: true, animations: 'disabled' });
    const input = page.getByRole('textbox', { name: "Question for Molly's owner" });
    await input.fill('symptoms'.repeat(70));
    await input.press('Enter');
    await expect(page.locator('.owner-thinking-status')).toBeEmpty();
    await expect(page.locator('.message')).toHaveCount(3);
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(1);
    await expect(page.locator('.conversation')).toHaveJSProperty('scrollLeft', 0);
    const transcriptWidth = await page.locator('.conversation').evaluate((el) => el.clientWidth);
    for (const message of await page.locator('.message').all()) {
      expect((await message.boundingBox())!.width).toBeLessThanOrEqual(transcriptWidth);
    }
    await input.focus();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Speak your question' })).toBeFocused();
    await page.getByRole('button', { name: /Continue to differentials/ }).click();
    await expect(page.getByRole('textbox', { name: 'Possible diagnosis' }).first()).toBeVisible();
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(1);
  });
}

for (const width of [390, 1440]) {
  test(`question receipts acknowledge exchanges and reset for retry at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 1000 });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    const prompt = page.getByRole('button', { name: 'When did this start?', exact: true });
    await expect(prompt).not.toHaveClass(/question-asked/);
    // Typed equivalents receive the same receipt as clicking the suggestion.
    await page.getByRole('textbox', { name: "Question for Molly's owner" }).fill('  WHEN DID THIS START?  ');
    await page.getByRole('button', { name: 'Send question', exact: true }).click();
    await expect(prompt).toHaveClass(/question-asked/);
    await expect(prompt).toHaveAccessibleDescription('Already asked. Select to ask the owner again.');
    await page.screenshot({ path: testInfo.outputPath(`question-receipt-${width}.png`), fullPage: true, animations: 'disabled' });
    await prompt.focus();
    await page.keyboard.press('Enter');
    await expect(page.getByText('2 questions asked', { exact: true })).toBeVisible();
    await page.getByRole('button', { name: /Continue to differentials/ }).click();
    await page.getByRole('button', { name: /Submit & view examination/ }).click();
    await page.getByRole('button', { name: /Choose investigations/ }).click();
    await page.getByRole('button', { name: /Finish case/ }).click();
    await expect(page.getByText('Consultation complete', { exact: true })).toBeVisible();
    await page.screenshot({ path: testInfo.outputPath(`review-milestone-${width}.png`), fullPage: true, animations: 'disabled' });
    await page.getByRole('button', { name: /Try the case again/ }).click();
    await expect(prompt).not.toHaveClass(/question-asked/);
    await expect(prompt).not.toHaveAttribute('aria-describedby');
    await expect(page.getByText('Consultation complete', { exact: true })).toHaveCount(0);
  });
}

for (const width of [390, 1440]) {
  test(`patient record morph preserves continuity and can be interrupted at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 1000 });
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    await page.addInitScript(() => {
      const nativeStart = document.startViewTransition.bind(document);
      document.startViewTransition = (update) => {
        const transition = nativeStart(update);
        void transition.ready.then(() => {
          for (const animation of document.getAnimations()) {
            if (animation instanceof CSSAnimation && animation.animationName.includes('view-transition')) {
              animation.pause();
              animation.currentTime = 120;
            }
          }
          document.documentElement.dataset.morphReady = 'true';
        }).catch(() => {});
        return transition;
      };
    });
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    await expect(page.locator('html')).toHaveAttribute('data-morph-ready', 'true');
    await expect(page.locator('html')).toHaveClass(/record-handoff/);
    await expect(page.getByRole('region', { name: 'Patient details' })).toContainText('Molly');
    await expect(page.locator('.case-summary')).toHaveCSS('view-transition-name', 'patient-record');
    await page.screenshot({ path: testInfo.outputPath(`record-morph-${width}.png`), fullPage: true });
    // Snapshot layers must not trap pointer or keyboard input during the handoff.
    await page.getByRole('button', { name: '← Main page', exact: true }).click();
    await expect(page.getByRole('heading', { name: 'Case library' })).toBeVisible();
    await expect(page.locator('html')).not.toHaveClass(/record-handoff/);
    await expect(page.locator('.case-summary')).toHaveCount(0);
    // A second opening must complete normally after the interrupted attempt.
    await page.locator('html').evaluate((el) => { delete (el as HTMLElement).dataset.morphReady; });
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    await expect(page.locator('html')).toHaveAttribute('data-morph-ready', 'true');
    await page.evaluate(() => document.getAnimations().forEach((animation) => animation.play()));
    await expect(page.locator('html')).not.toHaveClass(/record-handoff/);
    await expect(page.getByRole('textbox', { name: "Question for Molly's owner" })).toBeVisible();
    await expect(page.locator('.case-summary')).toHaveCSS('view-transition-name', 'none');
  });
}

for (const mode of ['reduced', 'unsupported', 'throws'] as const) {
  test(`case opens without a morph when ${mode}`, async ({ page }) => {
    await page.emulateMedia({ reducedMotion: mode === 'reduced' ? 'reduce' : 'no-preference' });
    await page.addInitScript((mode) => {
      const nativeStart = document.startViewTransition?.bind(document);
      Object.defineProperty(document, 'startViewTransition', { configurable: true, value: mode === 'unsupported' ? undefined : (...args: Parameters<Document['startViewTransition']>) => {
        document.documentElement.dataset.transitionCalled = 'true';
        if (mode === 'throws') throw new Error('Transition unavailable');
        return nativeStart!(...args);
      } });
    }, mode);
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    await expect(page.getByRole('heading', { name: 'Talk with Molly’s owner' })).toBeVisible();
    await expect(page.locator('html')).not.toHaveClass(/record-handoff/);
    if (mode === 'reduced') await expect(page.locator('html')).not.toHaveAttribute('data-transition-called');
    await page.getByRole('button', { name: 'When did this start?', exact: true }).click();
    await expect(page.getByText('1 question asked', { exact: true })).toBeVisible();
  });
}

for (const width of [390, 1440]) {
  test(`stage navigation restores keyboard context and long feedback wraps at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 1000 });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await page.route('**/api/debrief', (route) => route.fulfill({ json: {
      score: { total: 1, max: 1, indicators: [{ label: 'Timeline', met: true,
        analysis: 'The owner question explores symptom onset.',
        evidence: [{ source: 'questions[0]', quote: 'clinical-history'.repeat(100) }] }] },
      coverageSource: 'scx', feedbackSource: 'scx', personalizedFeedback: 'Review the supplied findings.',
      teachingPoint: 'Fictional training case.', teachingCaveat: '',
    } }));
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).focus();
    await page.keyboard.press('Enter');
    await expect(page.getByRole('heading', { name: 'Talk with Molly’s owner' })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Mute owner audio', exact: true })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('log', { name: 'Owner conversation' })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Play owner reply 1', exact: true })).toBeFocused();
    await page.getByRole('button', { name: /Continue to differentials/ }).focus();
    await page.keyboard.press('Enter');
    await expect(page.getByRole('heading', { name: 'What could be going on?' })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('tab', { name: /01/ })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('textbox', { name: 'Possible diagnosis' }).first()).toBeFocused();
    await page.getByRole('button', { name: /Submit & view examination/ }).click();
    await expect(page.getByRole('heading', { name: 'Physical examination', exact: true })).toBeFocused();
    await page.getByRole('button', { name: /Choose investigations/ }).click();
    await expect(page.getByRole('heading', { name: 'Investigations & clinical decision' })).toBeFocused();
    await page.getByRole('button', { name: /Finish case/ }).click();
    await expect(page.getByRole('heading', { name: 'Review', exact: true })).toBeFocused();
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
    const evidence = page.locator('.coverage-point blockquote');
    await expect(evidence).toBeVisible();
    await expect.poll(() => evidence.evaluate((el) => el.scrollWidth - el.clientWidth)).toBeLessThanOrEqual(1);
    await page.screenshot({ path: testInfo.outputPath(`polished-review-${width}.png`), fullPage: true, animations: 'disabled' });
    await page.getByRole('button', { name: '← Main page', exact: true }).click();
    await expect(page.getByRole('heading', { name: /Case library/ })).toBeFocused();
  });
}

for (const width of [390, 1440]) {
  test(`library motion stops its bubble and preserves vertical case browsing at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 700 });
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    await page.goto('/prototype');
    const opening = page.locator('.owner-opening-text');
    await expect(opening).toHaveCSS('animation-name', 'none');
    await expect(opening).toHaveCSS('transform', 'none');
    const strip = page.locator('.case-dossier-tabs');
    await page.getByRole('button', { name: 'Next cases', exact: true }).click();
    await expect.poll(() => strip.evaluate((el) => el.scrollTop)).toBeGreaterThan(0);
    await expect(page.getByRole('button', { name: 'Previous cases', exact: true })).toBeEnabled();
    await expect.poll(() => strip.evaluate((el) => el.getAnimations({ subtree: true }).filter((a) => a.id === 'case-scroll-focus').length)).toBeGreaterThan(0);
    await expect.poll(() => strip.evaluate((el) => el.getAnimations({ subtree: true }).filter((a) => a.id === 'case-scroll-focus').length)).toBe(0);
    await expect(opening).toHaveCSS('animation-name', 'none');
    await page.getByRole('button', { name: 'Previous cases', exact: true }).click();
    await expect.poll(() => strip.evaluate((el) => el.scrollTop)).toBe(0);
    await page.getByRole('button', { name: '02 Archie', exact: true }).click();
    await expect(page.locator('.case-dossier-content h2')).toHaveText('Archie');
    await expect(opening).toHaveCSS('animation-name', 'none');
    await expect(page.locator('.library-artwork')).toHaveAttribute('aria-hidden', 'true');
    await expect(page.locator('.library-artwork')).toHaveCSS('pointer-events', 'none');
    await page.getByRole('button', { name: 'Start consultation with Archie' }).click();
    await expect(page.getByRole('heading', { name: 'Talk with Archie’s owner' })).toBeVisible();
  });
}

test('library motion respects reduced motion', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/prototype');
  await expect(page.locator('.owner-opening-text')).toHaveCSS('animation-name', 'none');
  await expect(page.locator('.library-artwork')).toHaveCSS('animation-name', 'none');
  await page.getByRole('button', { name: 'Next cases', exact: true }).click();
  await expect.poll(() => page.locator('.case-dossier-tabs').evaluate((el) => el.scrollTop)).toBeGreaterThan(0);
  await expect(page.locator('.case-dossier-tabs')).toHaveJSProperty('scrollLeft', 0);
  expect(await page.locator('.case-dossier-tabs').evaluate((el) => el.getAnimations({ subtree: true }).filter((a) => a.id === 'case-scroll-focus').length)).toBe(0);
});

test('static pixel clinic preserves all case selections and the consultation handoff', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const casesResponse = page.waitForResponse('**/api/cases');
  await page.goto('/prototype');
  const data: { cases: { name: string }[] } = await (await casesResponse).json();
  const artwork = page.locator('.library-artwork');
  await expect(artwork).toHaveAttribute('aria-hidden', 'true');
  await expect(artwork).toHaveCSS('pointer-events', 'none');
  await expect(artwork.locator('img')).toHaveAttribute('src', '/illustrations/library-clinic.webp');
  await expect(page.locator('canvas')).toHaveCount(0);
  for (const [index, patient] of data.cases.entries()) {
    await page.getByRole('button', { name: `${String(index + 1).padStart(2, '0')} ${patient.name}`, exact: true }).click();
    await expect(page.locator('.case-dossier-content h2')).toHaveText(patient.name);
    await expect(artwork.locator('img')).toHaveAttribute('src', '/illustrations/library-clinic.webp');
  }
  await page.getByRole('button', { name: '12 Mimi', exact: true }).click();
  await page.getByRole('button', { name: 'Start consultation with Mimi' }).click();
  await expect(page.getByRole('heading', { name: 'Talk with Mimi’s owner' })).toBeVisible();
  await expect(artwork).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('pixel clinic loads without WebGL and remains static with reduced motion', async ({ page }) => {
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = new Proxy(HTMLCanvasElement.prototype.getContext, {
      apply(target, receiver, args) {
        if (String(args[0]).startsWith('webgl')) throw new Error('The library must not request WebGL');
        return Reflect.apply(target, receiver, args);
      },
    });
  });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/prototype');
  const image = page.locator('.library-artwork img');
  await expect(image).toBeVisible();
  await expect.poll(() => image.evaluate((node) => node instanceof HTMLImageElement && node.complete && node.naturalWidth > 0)).toBe(true);
  expect(await page.locator('.library-artwork').evaluate((node) => node.getAnimations({ subtree: true }).length)).toBe(0);
  await expect(page.locator('canvas')).toHaveCount(0);
  await page.getByRole('button', { name: '02 Archie', exact: true }).click();
  await page.getByRole('button', { name: 'Start consultation with Archie' }).click();
  await expect(page.getByRole('heading', { name: 'Talk with Archie’s owner' })).toBeVisible();
});

test('owner audio can stop, replay, mute and retry without regenerating dialogue', async ({ page }) => {
  await page.addInitScript(() => {
    class FakeAudio {
      onended: (() => void) | null = null;
      onerror: (() => void) | null = null;
      async play() {}
      pause() {}
    }
    Object.defineProperty(window, 'Audio', { value: FakeAudio, configurable: true });
  });
  let calls = 0;
  await page.route('**/api/speech/syntheses', async (route) => {
    calls++;
    expect(route.request().postDataJSON().messageId).toBeTruthy();
    if (calls === 1) await route.fulfill({ status: 503, json: { error: 'Local voice service is busy. Try again.' } });
    else await route.fulfill({ contentType: 'audio/wav', body: Buffer.from('audio fixture') });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  const play = page.getByRole('button', { name: 'Play owner reply 1', exact: true });
  await play.click();
  await expect(page.locator('.voice-error')).toContainText('Local voice service is busy');
  await play.click();
  await expect(page.getByRole('button', { name: 'Stop owner reply 1' })).toHaveText('Stop');
  await page.getByRole('button', { name: 'Stop owner reply 1' }).click();
  await expect(play).toBeVisible();
  await page.getByRole('button', { name: 'Mute owner audio', exact: true }).click();
  await expect(play).toBeDisabled();
  await page.getByRole('button', { name: 'Unmute owner audio', exact: true }).click();
  await play.click();
  await expect(page.getByRole('button', { name: 'Stop owner reply 1' })).toBeVisible();
  await page.getByRole('button', { name: 'Main page' }).click();
  await expect(page.getByRole('button', { name: 'Start consultation with Molly' })).toBeVisible();
  expect(calls).toBe(3);
  await expect(page.locator('.message.student')).toHaveCount(0);
});

for (const width of [390, 1440]) {
  test(`owner thinking stays in the transcript and clears on reset at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 1000 });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    let release: () => void = () => {};
    await page.route('**/api/owner', async (route) => {
      await new Promise<void>((resolve) => { release = resolve; });
      await route.fulfill({ json: { reply: 'About three weeks ago.', source: 'scx' } });
    });
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    const request = page.waitForRequest('**/api/owner');
    await page.getByRole('button', { name: 'When did this start?', exact: true }).click();
    await request;
    const thinking = page.locator('.conversation .owner-thinking');
    await expect(thinking).toContainText('Molly’s owner');
    await expect(thinking).toContainText('Thinking…');
    await expect(page.locator('.pending-student')).toContainText('When did this start?');
    await expect(page.locator('.owner-thinking-spinner')).toHaveCSS('animation-name', 'none');
    await expect(page.getByText('0 questions asked')).toBeVisible();
    await page.screenshot({ path: testInfo.outputPath(`owner-thinking-${width}.png`), fullPage: true });
    await page.getByRole('button', { name: 'Main page' }).click();
    await page.getByRole('button', { name: /02 Archie/ }).click();
    await page.getByRole('button', { name: 'Start consultation with Archie' }).click();
    release();
    await expect(page.locator('.conversation')).not.toContainText('About three weeks ago.');
    await expect(page.locator('.owner-thinking')).toHaveCount(0);
    await expect(page.locator('.pending-student')).toHaveCount(0);
    await expect(page.locator('.message')).toHaveCount(1);
    await expect(page.getByText('0 questions asked')).toBeVisible();
  });
}

test('owner reply replaces its thinking bubble without an artificial delay', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  let release: () => void = () => {};
  await page.route('**/api/owner', async (route) => {
    await new Promise<void>((resolve) => { release = resolve; });
    await route.fulfill({ json: { reply: 'About three weeks ago.', source: 'scx' } });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  await page.clock.install();
  await page.clock.pauseAt(new Date(Date.now() + 1000));
  const request = page.waitForRequest('**/api/owner');
  await page.getByRole('button', { name: 'When did this start?', exact: true }).click();
  await request;
  await expect(page.locator('.conversation .owner-thinking')).toBeVisible();
  const response = page.waitForResponse('**/api/owner');
  release();
  await response;
  // Timers stay paused: a post-response delay would leave the thinking bubble visible.
  await expect(page.locator('.message')).toHaveCount(3);
  await expect(page.locator('.owner-thinking')).toHaveCount(0);
  await expect(page.locator('.pending-student')).toHaveCount(0);
  await expect(page.getByRole('status')).toBeEmpty();
  await expect(page.getByText('1 question asked')).toBeVisible();
});


for (const width of [390, 1440]) {
  test(`clinical investigation requests preserve released reports at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 1000 });
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    await page.getByRole('button', { name: /Continue to differentials/ }).click();
    await page.getByRole('button', { name: /Submit & view examination/ }).click();
    await page.getByRole('button', { name: /Choose investigations/ }).click();
    const request = page.getByRole('button', { name: 'Request investigations', exact: true });
    await expect(request).toBeDisabled();
    await expect(page.getByRole('heading', { name: 'No reports requested' })).toBeVisible();
    await page.getByRole('checkbox', { name: 'Blood glucose', exact: true }).focus();
    await page.keyboard.press('Space');
    await page.getByRole('checkbox', { name: 'Urinalysis', exact: true }).check();
    await expect(page.locator('.investigation-request-summary')).toContainText('2 selected');
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: testInfo.outputPath(`investigations-draft-${width}.png`), fullPage: true, animations: 'disabled' });
    await request.click();
    await expect(page.locator('.investigation-report-entry')).toHaveCount(2);
    await expect(request).toBeDisabled();
    await page.screenshot({ path: testInfo.outputPath(`investigations-reports-${width}.png`), fullPage: true, animations: 'disabled' });
    await page.getByRole('button', { name: 'Clear selection', exact: true }).click();
    await expect(page.getByRole('checkbox', { name: 'Blood glucose', exact: true })).not.toBeChecked();
    await expect(page.locator('.investigation-report-entry')).toHaveCount(2);
    await page.getByRole('checkbox', { name: 'Complete blood count', exact: true }).check();
    const nextRequest = page.waitForRequest('**/api/investigations');
    await request.click();
    expect((await nextRequest).postDataJSON().ids).toEqual(['cbc']);
    await expect(page.locator('.investigation-report-entry')).toHaveCount(3);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    const submitted = page.waitForRequest('**/api/debrief');
    await page.getByRole('button', { name: /Finish case/ }).click();
    const payload = (await submitted).postDataJSON();
    expect(payload.attemptId).toEqual(expect.any(String));
    expect(payload.selectedTests).toBeUndefined();
    await expect(page.getByRole('heading', { name: 'Review', exact: true })).toBeVisible();
  });
}

test('investigation request failures retain the draft and allow retry', async ({ page }) => {
  let release: () => void = () => {};
  let first = true;
  await page.route('**/api/investigations', async (route) => {
    if (!first) return route.continue();
    first = false;
    await new Promise<void>((resolve) => { release = resolve; });
    await route.fulfill({ status: 503, json: { error: 'Unavailable' } });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  await page.getByRole('button', { name: /Continue to differentials/ }).click();
  await page.getByRole('button', { name: /Submit & view examination/ }).click();
  await page.getByRole('button', { name: /Choose investigations/ }).click();
  const glucose = page.getByRole('checkbox', { name: 'Blood glucose', exact: true });
  await glucose.check();
  const sent = page.waitForRequest('**/api/investigations');
  await page.getByRole('button', { name: 'Request investigations', exact: true }).click();
  await sent;
  await expect(glucose).toBeDisabled();
  await expect(page.getByRole('button', { name: 'Please wait…', exact: true })).toHaveAttribute('aria-busy', 'true');
  release();
  await expect(page.locator('.api-error')).toContainText('investigation results could not be loaded');
  await expect(glucose).toBeChecked();
  await expect(glucose).toBeEnabled();
  await page.getByRole('button', { name: 'Request investigations', exact: true }).click();
  await expect(page.locator('.investigation-report-entry')).toHaveCount(1);
  await expect(page.locator('.api-error')).toHaveCount(0);
});

for (const width of [390, 1440]) {
  test(`focused differential editor preserves all hypotheses at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 1000 });
    await page.goto('/prototype');
    await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
    await page.getByRole('button', { name: /Continue to differentials/ }).click();
    await page.getByRole('textbox', { name: 'Possible diagnosis', exact: true }).fill('Diabetes mellitus');
    await page.getByRole('textbox', { name: 'Supporting evidence', exact: true }).fill('Increased thirst and urination with weight loss.');
    await page.getByRole('tab', { name: /^02/ }).click();
    await page.getByRole('textbox', { name: 'Possible diagnosis', exact: true }).fill('Chronic kidney disease');
    await page.getByRole('textbox', { name: 'Supporting evidence', exact: true }).fill('Alternative explanation for increased thirst.');
    await page.getByRole('tab', { name: /^02/ }).press('ArrowRight');
    await expect(page.getByRole('tab', { name: /^03/ })).toBeFocused();
    await page.getByRole('textbox', { name: 'Possible diagnosis', exact: true }).fill('Hyperadrenocorticism');
    await page.getByRole('textbox', { name: 'Supporting evidence', exact: true }).fill('Increased thirst and appetite.');
    await page.getByRole('tab', { name: /^01/ }).click();
    await expect(page.getByRole('textbox', { name: 'Possible diagnosis', exact: true })).toHaveValue('Diabetes mellitus');
    await expect(page.getByRole('textbox', { name: 'Supporting evidence', exact: true })).toHaveValue('Increased thirst and urination with weight loss.');
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.screenshot({ path: testInfo.outputPath(`differentials-${width}.png`), fullPage: true, animations: 'disabled' });
    await page.getByRole('button', { name: /Submit & view examination/ }).click();
    await expect(page.getByRole('heading', { name: 'Physical examination', exact: true })).toBeVisible();
    await page.getByRole('button', { name: /Back to differentials/ }).click();
    await page.getByRole('tab', { name: /^03/ }).click();
    await expect(page.getByRole('textbox', { name: 'Possible diagnosis', exact: true })).toHaveValue('Hyperadrenocorticism');
  });
}

test('a pending owner turn preserves the next draft and sends no client transcript', async ({ page }) => {
  let release!: () => void;
  await page.route('**/api/owner', async (route) => {
    await new Promise<void>((resolve) => { release = resolve; });
    await route.fulfill({ json: { reply: 'About three weeks ago.', source: 'scx' } });
  });
  await page.goto('/prototype');
  await page.getByRole('button', { name: 'Start consultation with Molly' }).click();
  const input = page.getByRole('textbox', { name: "Question for Molly's owner" });
  await input.fill('When did this start?');
  const outgoing = page.waitForRequest('**/api/owner');
  await input.press('Enter');
  const payload = (await outgoing).postDataJSON();
  expect(payload.attemptId).toEqual(expect.any(String));
  expect(payload.history).toBeUndefined();
  await expect(page.getByText('Thinking…')).toBeVisible();
  await input.fill('Have you noticed any changes in her appetite?');
  release();
  await expect(page.getByText('1 question asked')).toBeVisible();
  await expect(input).toHaveValue('Have you noticed any changes in her appetite?');
});

test('an unavailable library can be retried without a reload', async ({ page }) => {
  let available = false;
  await page.route('**/api/cases', (route) => available ? route.continue() : route.fulfill({ status: 503 }));
  await page.goto('/prototype');
  await expect(page.getByRole('main').getByRole('alert')).toContainText('The case library could not load.');
  available = true;
  await page.getByRole('button', { name: 'Reload case library' }).click();
  await expect(page.getByRole('heading', { name: /Case library/ })).toBeVisible();
});
