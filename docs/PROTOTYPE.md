# Veterinary simulation prototype

Run the following commands from the repository root. Install dependencies with `npm install`. Start Ollama, run `ollama pull qwen3.5:9b` if the model is not installed, then run `npm run prototype` and open [http://localhost:3000/prototype](http://localhost:3000/prototype). This starts the Next.js frontend on port 3000 and a Python standard-library API on port 8000. Next.js proxies `/api/*` requests to Python. Set `OLLAMA_MODEL` to choose another installed model.

The clinical workspace layout is the selected design. It keeps consultation progress on the left, the current task in the centre, and case context on the right. The complete session state is visible in the expandable **Prototype state** panel.

The route in `app/prototype/page.tsx` is a thin entry point. Its implementation,
UI components and browser-safe contracts live in `features/consultation/`,
following [the project layout](layout.md). The Python API remains under `backend/`.

The sole available case uses the fictional Molly owner example in `examples/colab/owner_dialogue_demo.jsonl`. The Python service uses local Ollama inference with `qwen3.5:9b` for owner dialogue and a short debrief comment. Examination findings, investigation results, the five checklist indicators, and the teaching point stay fixed in Python. Replies that ask for hidden answers or exact unknown measurements use approved text. If Ollama is unavailable or returns unusable output, the interface labels the scripted fallback. These are illustrative prototype materials, not educator-reviewed clinical content. There is no account, database, or persistence; reloading the page resets the session.

Set `VETSIM_INFERENCE_MODE=scripted` to run without Ollama. The Playwright suite uses this mode and separate ports so it does not depend on a local model or interfere with a development server.
