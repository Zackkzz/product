<!-- impeccable:product-schema 1 -->
# VetTutor

## Platform
web

## Users
Veterinary students practising clinical consultations using fictional cases.

## Product Purpose
Let students interview an owner, record differentials, review examination findings, choose investigations, make a clinical decision, and review formative feedback.

## Positioning
A staged consultation simulator with twenty case-specific memories and AI owner dialogue. Findings are revealed as the student progresses.

## Operating Context
The public `/` entrance introduces the practice flow and links to the full case library and consultation at `/prototype`. Students select a patient, ask history questions, compare possible diagnoses, inspect findings, and reflect on their reasoning in a browser workspace. Questions can be typed or transcribed with local voice transcription, reviewed, and submitted by the student.

## Capabilities and Constraints
Next.js, React and TypeScript frontend; Python API and inference through the course LiteLLM gateway. Preserve all case content, staged disclosure, retry, errors and reset behavior. Attempt state is held in memory. Questions and debrief submissions go to the course inference service. No authentication or database persistence. Cases and feedback are illustrative and not clinically reviewed. Voice input uses browser recording and local Faster Whisper; owner audio uses local Kokoro-82M with a fixed speaker and four delivery profiles. Microphone permission and installed speech models are required; typed questions remain available.

## Brand Commitments
VetTutor name. The consultation workspace retains ink-blue navigation, white working surfaces, Manrope headings and DM Sans body. In the live design session the user explicitly requested a more playful, less professional case library and selected a visual-novel composition, later refined to the quieter Ivory & Ink palette with a matching neutral header. The user subsequently requested the same static pixel-art style as the entrance, replacing the library’s 3D mascot with a clinic interior background. Its selected details are a signature patient heading, an owner-dialogue opening, a framed presenting concern, and a compact animated start button. Preserve the selected rounded consultation question field, microphone control, and separate navy circular paper-plane send button. Owner/student roles must stay clear. Do not add invented scores, levels, rewards, online status, or clinical claims to suggest a game.

## Evidence on Hand
README.md, docs/project_proposal.md, features/consultation/, knowledge/, and the working /prototype route. No approved clinical claims or learning-outcome metrics. The user replaced the previous entrance direction C with a static 2D pixel-art veterinary clinic background, preserving the entrance content and user flow. The editable Figma design is https://www.figma.com/design/2NoXaAVbVZceKd7LGJ3KBW; composer nodes are 2:343 and 2:408, with desktop/mobile conversation concepts at 29:150 and 29:256. DESIGN.md records the visual system.

## Product Principles
- Make the current patient and consultation stage immediately clear.
- Keep reading and recording clinical reasoning central.
- Preserve staged information disclosure.
- Describe prototype limitations accurately.
