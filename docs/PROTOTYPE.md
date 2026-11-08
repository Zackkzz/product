# Veterinary simulation prototype

Run `npm run voice:setup` once after configuring `LITELLM_API_KEY` in `.env.local`, then `npm run product` to start Next.js, the Python API and local voice. Open http://127.0.0.1:3000/ and choose **Explore cases**; http://127.0.0.1:3000/prototype opens the library directly. See [HYBRID.md](HYBRID.md) for the full setup and approved remote model assignments. `npm run frontend` starts only Next.js. `npm run prototype` starts the API and frontend without speech for tests.

The clinical workspace layout is the selected design. It keeps consultation progress on the left, the current task in the centre, and case context on the right. The complete session state is visible in the expandable **Prototype state** panel.

The route in `app/prototype/page.tsx` is a thin entry point. Its implementation,
UI components and browser-safe contracts live in `features/consultation/`,
following [the project layout](layout.md). The Python API remains under `backend/`.

The library contains 20 cases: Molly plus 19 cases drawn from the existing dataset's training split, one per selected family. Each has its own Markdown file in `knowledge/`. The files contain patient details, scenario, owner-visible facts, unknowns, malicious-prompt handling and a private structured clinical record. Existing synthetic cases retain source IDs, versions and review status. Validation and held-out cases are not used for the library.

`backend/cases.py` loads these records at API startup; restart the service after editing them. The public case endpoints expose only initial details and investigation choices. Selecting a case retrieves its public record; every stage request carries `caseId` and the server-issued `attemptId`. On each owner turn, the backend retrieves only that case's owner-visible Markdown sections into the system message. The private record and answer key are excluded from owner inference. This is direct retrieval by case ID, without embeddings or a vector database. Accepted owner turns and released investigation results are held by the API for the current in-memory attempt. The feedback model receives the submitted work, checklist, and case teaching context. Examination and investigation results remain fixed, stage-specific fictional records from the Markdown files.

Owner replies use everyday first-person speech and adapt their detail to the question and scenario. Open questions can receive a fuller explanation; simple checks can stay brief. Conversational tone must never add facts missing from the selected owner memory.

All owner replies, checklist assessments and personalized debrief comments use the approved models behind the course LiteLLM gateway. There are no keyword answer shortcuts, scripted inference mode or answer fallbacks. Model outages, empty replies and invalid coverage citations return a retryable API error; the UI keeps the student's work. The five checklist criteria and teaching points come from the selected case. Coverage citations are verified against submitted student evidence before being displayed. Prompt boundaries guide the model against role changes and prompt injection; they do not guarantee model compliance.

**Main page** is available at every consultation stage, including while a model request is pending. It returns to the case library and clears the current attempt. Late responses cannot modify a newly selected case. **Try the case again** restarts the same case. There is no account, database or persistence; reloading also resets the session.

These cases remain illustrative, synthetic and unreviewed. Application tests use model mocks at the test boundary; the runtime requires SCX.ai credentials. Live model behaviour and clinical suitability need separate review.

Owner speech uses local Kokoro-82M with a fixed speaker and four delivery profiles: neutral, concerned, uncertain and reassured. The remote owner model selects the profile alongside the text; Python validates both and stores them together for playback. See [HYBRID.md](HYBRID.md#delivery-selection) for setup and boundaries.
