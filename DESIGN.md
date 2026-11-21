---
"name": "VetTutor — Ivory Library and Clinical Workspace"
"description": "A restrained clinical workspace for staged veterinary consultation practice."
"colors":
  "entrance-ink": "#122b3f"
  "entrance-ivory": "#f6f5f1"
  "entrance-blue": "#bdd2e5"
  "navy": "#1e3549"
  "blue": "#325e7e"
  "ink": "#253443"
  "muted": "#5b6b78"
  "line": "#dce1e5"
  "wash": "#edf2f5"
  "paper": "#f6f5f1"
  "white": "#fff"
  "success": "#306b58"
  "selected": "#dceaf4"
  "sidebar": "#edf2f5"
  "action-hover": "#345772"
  "focus": "#4b7798"
  "composer-focus": "#4b7798"
  "focus-halo": "#e7eef4"
  "error": "#8b3d28"
  "error-surface": "#fff4ef"
  "selection-ink": "#234e6d"
  "selection-border": "#7797af"
  "context": "#edf2f5"
  "owner-surface": "#f1f5f7"
  "student-surface": "#e1edf6"
  "field-border": "#7b8f9e"
  "success-surface": "#e5f0e9"
  "success-border": "#87a795"
"typography":
  "entrance-display":
    "fontFamily": "Manrope, sans-serif"
    "fontSize": "clamp(40px, 4.55vw, 76px)"
    "fontWeight": 800
    "lineHeight": 1.12
    "letterSpacing": "-0.035em"
  "headline":
    "fontFamily": "Manrope, sans-serif"
    "fontSize": "44px"
    "fontWeight": 800
    "lineHeight": 1.25
    "letterSpacing": "-0.035em"
  "patient-name":
    "fontFamily": "Manrope, sans-serif"
    "fontSize": "48px"
    "fontWeight": 700
    "lineHeight": 1.05
    "letterSpacing": "-0.04em"
  "stage-title":
    "fontFamily": "Manrope, sans-serif"
    "fontSize": "28px"
    "fontWeight": 700
    "lineHeight": 1.35
    "letterSpacing": "-0.035em"
  "body":
    "fontFamily": "DM Sans, sans-serif"
    "fontSize": "14px"
    "fontWeight": 400
    "lineHeight": 1.65
  "owner-statement":
    "fontFamily": "DM Sans, sans-serif"
    "fontSize": "18px"
    "fontWeight": 400
    "lineHeight": 1.65
    "letterSpacing": "-0.015em"
  "label":
    "fontFamily": "DM Sans, sans-serif"
    "fontSize": "12px"
    "fontWeight": 600
    "lineHeight": 1.6
  "caption":
    "fontFamily": "DM Sans, sans-serif"
    "fontSize": "11px"
    "fontWeight": 400
  "composer-mobile":
    "fontFamily": "DM Sans, sans-serif"
    "fontSize": "16px"
    "fontWeight": 400
    "lineHeight": 1.65
"rounded":
  "small": "6px"
  "control": "7px"
  "selection": "8px"
  "surface": "12px"
  "composer": "24px"
"spacing":
  "page-gutter": "40px"
  "section-gap": "24px"
  "control-gap": "12px"
  "4": "4px"
  "6": "6px"
  "8": "8px"
  "10": "10px"
  "12": "12px"
  "14": "14px"
  "16": "16px"
  "18": "18px"
  "20": "20px"
  "22": "22px"
  "24": "24px"
  "28": "28px"
  "30": "30px"
  "32": "32px"
  "38": "38px"
  "40": "40px"
  "44": "44px"
  "48": "48px"
  "54": "54px"
  "64": "64px"
"components":
  "owner-channel":
    "backgroundColor": "{colors.white}"
    "rounded": "14px"
  "differential-editor":
    "backgroundColor": "{colors.white}"
    "rounded": "12px"
    "padding": "22px"
  "workflow-action":
    "backgroundColor": "{colors.navy}"
    "textColor": "{colors.white}"
    "rounded": "30px"
    "padding": "9px 10px 9px 22px"
  "workflow-action-secondary":
    "backgroundColor": "{colors.white}"
    "textColor": "{colors.ink}"
    "rounded": "30px"
    "padding": "9px 10px 9px 22px"
  "entrance-action":
    "backgroundColor": "{colors.entrance-ivory}"
    "textColor": "{colors.entrance-ink}"
    "rounded": "30px"
    "padding": "14px 26px"
  "button-primary":
    "backgroundColor": "{colors.navy}"
    "textColor": "{colors.white}"
    "typography": "{typography.label}"
    "rounded": "{rounded.control}"
    "padding": "12px 16px"
  "button-primary-hover":
    "backgroundColor": "{colors.action-hover}"
  "button-secondary":
    "backgroundColor": "{colors.selected}"
    "textColor": "{colors.selection-ink}"
    "typography": "{typography.label}"
    "rounded": "{rounded.control}"
    "padding": "10px 14px"
    "height": "42px"
  "button-text":
    "backgroundColor": "transparent"
    "textColor": "{colors.blue}"
    "rounded": "0px"
    "padding": "10px 0"
  "text-field":
    "backgroundColor": "{colors.white}"
    "textColor": "{colors.ink}"
    "rounded": "{rounded.control}"
    "padding": "12px"
  "stage-navigation":
    "backgroundColor": "{colors.selected}"
    "textColor": "{colors.selection-ink}"
    "rounded": "{rounded.selection}"
    "padding": "14px 10px"
  "question-chip":
    "backgroundColor": "{colors.white}"
    "textColor": "#486377"
    "rounded": "{rounded.small}"
    "padding": "9px 11px"
  "patient-record":
    "backgroundColor": "{colors.white}"
    "textColor": "{colors.ink}"
    "rounded": "{rounded.surface}"
    "padding": "32px"
  "case-selection":
    "backgroundColor": "{colors.selected}"
    "textColor": "{colors.selection-ink}"
    "rounded": "{rounded.selection}"
    "padding": "14px 12px"
  "chat-composer":
    "backgroundColor": "{colors.white}"
    "textColor": "{colors.ink}"
    "rounded": "{rounded.composer}"
    "padding": "1px 2px 1px 18px"
    "height": "48px"
  "message-owner":
    "backgroundColor": "{colors.owner-surface}"
    "textColor": "{colors.ink}"
    "padding": "14px 16px"
---

# Design System: VetTutor — Ivory Library and Clinical Workspace

## Overview

**Creative North Star: "Casebook and Conversation"**

VetTutor opens with an ink-navy pixel-art clinic entrance at `/`, then pairs a playful ivory case library with a legible clinical consultation workspace at `/prototype`. The library uses the user-selected visual-novel composition, ivory and white surfaces, navy controls, and an owner-dialogue opening. The consultation preserves white working surfaces, blue-gray context, and the selected rounded composer. It supports reading case information and recording clinical reasoning through a consistent, restrained control vocabulary.

The hierarchy comes from spacing, type, borders, and selection states. Compact labels support larger patient names and stage headings; clinical information remains the visual priority. This document records the implemented web UI. The newer Figma conversation layouts remain design concepts until implemented.

The public entrance uses a static 2D pixel-art neighbourhood veterinary clinic at blue hour, with warm windows, sage foliage, a dog and a cat. The user requested replacing the previous animated 3D scene. Ink-navy sky provides space for the semantic headline, navigation and entry action. The case library continues this pixel-art world inside the same clinic, with a static interior behind the existing ivory and white working surfaces.

**Key Characteristics:**
- An ink-navy public entrance with ivory and slate-blue type, leading into the ivory library.
- Ink-blue actions and navigation with neutral working surfaces.
- Manrope headings and DM Sans controls, labels, and prose.
- Flat panels, subtle dividers, and restrained selection fills.
- A pill-shaped chat field with microphone and a separate circular send action.

Source of truth: [implemented styles](app/styles.css), [consultation UI](features/consultation/components/consultation-prototype.tsx), [progress navigation](features/consultation/components/progress-panel.tsx), and [patient context](features/consultation/components/patient-context.tsx). The entrance is implemented in [entrance UI](features/entrance/components/vettutor-entrance.tsx), [entrance styles](features/entrance/entrance.css); its selected composition remains scoped by the [surface contract](.impeccable/surfaces/app-page-tsx.md). Product facts belong in [PRODUCT.md](PRODUCT.md). Token values in the frontmatter are normative; prose explains their use.

## Colors

The palette uses cool blue accents against quiet neutral surfaces. Preserve the source token names rather than substituting an unrelated palette.

### Primary

- **Entrance Ink** (`entrance-ink`): the public entrance stage and the ink on its ivory action.
- **Entrance Slate Blue** (`entrance-blue`): the second headline line and visible keyboard focus on the dark stage.

- **Clinical Navy** (`navy`): app header, primary actions, send button, and debrief score surface.
- **Practice Blue** (`blue`): secondary action text, caret, active stage numbers, and selected controls.
- **Action Hover** (`action-hover`): hover treatment for filled primary actions.
- **Selection Wash** (`selected`): selected case rows. Stage navigation uses its own slightly different source selection fill.

### Neutral

- **Entrance Ivory** (`entrance-ivory`): entrance headline, brand, and primary action surface; it shares the library paper ground.

- **Clinical Ink** (`ink`): primary reading and input text.
- **Slate Text** (`muted`): metadata, supporting copy, and placeholders.
- **Quiet Divider** (`line`): boundaries between fields, panels, and sections.
- **Cool Wash** (`wash`): lightweight interactive hover surfaces.
- **Off-white Paper** (`paper`): page ground.
- **Working White** (`white`): case records, form fields, and the central working surface.
- **Context Blue-gray** (`sidebar` / `context`): the consultation stage rail. The cool paper ground separates the case library from white patient records.

### Semantic and interaction roles

The library uses the selected **Ivory & Ink** palette: canvas `#f6f5f1`, white record and case tiles, selected case `#e8edf2`, primary ink `#24394d`, supporting ink `#5e6a75`, and primary action `#243b52`. The matching global header is `#fbfaf7`. Subtle borders use `#c9cfd5` on panels and `#b9c2ca` on case tiles. The static clinic interior uses warm ivory, muted sage and slate-blue illustration behind opaque working panels; exposed introductory text and the case-selection label use primary ink. The following base tokens govern the consultation workspace; library overrides are scoped to `.game-story.theme-ivory`.

Selection uses `selected`, `selection-ink`, and `selection-border` together across the case index, active stage, and investigation choices. Patient initials share this blue identity. Student messages use `student-surface` and blue ink; owner messages and the library owner statement use `owner-surface`. Speaker labels, alignment, and initials remain the non-color cues.

Returned investigation findings use a white report sheet with a cool neutral patient header and fine blue-gray borders. Blue selection and report-availability text communicate request state, independently of whether the fictional finding is normal or abnormal. Green marks acknowledged exchanges, completed steps, and met checklist indicators; it does not classify clinical findings. `success-surface` and `success-border` provide these semantic state boundaries.

`field-border` is stronger than decorative dividers so editable fields and choice controls remain identifiable. Focus uses a deeper blue on light surfaces and pale blue on the navy header.

- **Completion Green** (`success`): completed stages and positive indicators; it is a semantic color rather than a second brand accent.
- **Focus Blue** (`focus`): general keyboard focus outlines.
- **Composer Focus** (`composer-focus`) and **Focus Halo** (`focus-halo`): focused chat field boundary and halo.
- **Error Ink** (`error`) and **Error Ground** (`error-surface`): retryable API error callouts. Voice errors have a separate muted brown source color.

**The One Action Voice Rule.** Use navy for primary actions; use the established blue and neutral treatments for secondary actions and selection. Do not introduce a competing brand accent.

## Typography

**Heading Font:** Manrope, with a sans-serif fallback.
**Body and Control Font:** DM Sans, with a sans-serif fallback.

Fonts are currently imported from Google Fonts. Headings establish patient and stage identity; the body face keeps long messages and small controls coherent. The general body size is the frontmatter body size, while the documented line height describes paragraphs and chat prose rather than every browser element.

### Hierarchy

- **Entrance display:** the `entrance-display` role; at 760px and below, the headline uses `clamp(35px, 6.8vw, 48px)` with 1.14 line height. The second line uses slate blue. Supporting entrance prose scales from 16px to 23px; the main action is 20px, reducing to 17px on compact screens.
- **Library headline:** the `headline` role; reduces to 32px in compact layouts.
- **Patient name:** the library uses the `patient-name` role at 48px and weight 700, reducing to 40px in compact layouts. The signature arrangement places the name on the left and a 36px initial on the right; long names wrap.
- **Stage title:** the `stage-title` role; reduces to 25px at the compact breakpoint.
- **Owner statement:** the `owner-statement` role; reduces to 16px in the intermediate layout and is 17px on phones.
- **Body:** the `body` role; the current phone transcript uses 13px message text.
- **Labels:** the `label` role for actions and field labels. Supporting captions range from 10px to 12px.
- **Composer and editable fields:** 14px normally, increasing to the `composer-mobile` role on phones.
- **Logo:** Manrope at 25px, weight 800; reduces to 22px in the compact header.

Headings use the observed tight tracking; patient indices and stage numbers use tabular numerals. Stage headings are capped at 32ch and the library owner statement at 68ch. Messages are capped at the smaller of 92% of the transcript or 74ch, with wrapping safeguards for unbroken text.

## Layout

The public entrance is a separate full-width surface. Its first stage uses the viewport height with a 720px minimum, a header aligned to 4.35% horizontal insets, a centered headline and action above the clinic illustration, and a consultation sequence along the bottom. At 760px and below, the stage minimum becomes 860px, insets become 22px, and the scene is reframed below the headline. The sequence wraps into a compact grid; between 761px and 1100px it uses two rows. A following ivory “How it works” section uses a 1240px maximum width, two introductory columns and three explanatory columns, stacking at 760px. Both Explore cases actions open `/prototype`; the header and sequence link to the guide anchor.

The case library background spans the viewport while its existing content remains 1216px wide; the consultation workspace is constrained to 1360px. Headers remain 84px high and reduce to 72px in compact layouts. The header carries the identity and, during a consultation, the return action.

The library places a patient index beside the selected record. The record uses a neutral signature header: a large patient name at left, a small filled blue-gray initial at right, and demographics separated by a fine rule. The record body shares the white panel surface. The owner statement becomes a dialogue bubble with an explicit owner label and an O initial. The presenting concern uses a label inset into a fine annotation frame. Navy stays concentrated in navigation and primary actions. The current library uses a 190px case index and flexible record with a 24px gap. Its full-width ground has no outer margin or rounded frame; desktop padding is 56px above, 60px below, and the greater of 32px or the centered 1216px content inset horizontally. At 760px and below, padding is 32px horizontally and above, with 40px below, and the index moves above the record as a two-column list. At 360px and below, library padding becomes 24px with 32px below. Record header and body insets remain 20px on compact screens. The consultation-step guide is a collapsed disclosure at the bottom of the record, available by keyboard or pointer. On phones, the index becomes a two-column list above the record.

The consultation workspace uses a 210px stage rail and a flexible work area capped at 1040px and centered within its column. Patient identity, demographics, presenting concern, and the fictional-patient label form one inline summary above the current task. The separate patient sidebar and duplicate session counter have been removed. Prototype diagnostics remain collapsed below the task.

Repeated patient-overview labels, header badges, decorative profile initials, and readiness copy were removed because the patient record, stage rail, and action label already communicate that information. The outer transcript card was also removed; individual messages retain their speaker labels and bubble boundaries. The review caveat and current-tab storage limit remain visible in the library.

Observed breakpoints:

| Condition | Structural behavior |
| --- | --- |
| At least 1400px | Wider patient index; library retains a two-column reading layout. |
| At most 1190px | Stage rail narrows to 190px; the inline patient summary wraps concern onto a separate row. |
| At most 960px | Consultation becomes one column with horizontal stage navigation; page gutters reduce to 32px. Full stage names remain available to assistive technology. |
| At most 760px | Compact header and 24px page gutters; shorter empty transcript. |
| At most 540px | Library stacks; patient index becomes two columns with two complete rows visible. Stage actions and finding grids stack; editable fields use larger type. Bottom padding respects the safe area. |
| At most 360px | Gutters reduce to 16px and all five stage numbers fit in one row; labels remain accessible. |

Use the semantic spacing roles for consultation layout: `section-gap` separates task sections at 24px; `control-gap` groups chat suggestions, composer, and feedback at 12px. `page-gutter` aligns header and content and adapts from 40px to 32px, 24px, then 16px. Other component spacing remains an observed set rather than a universal mathematical scale. The patient index uses complete visible rows rather than clipped row fragments.

## Elevation & Depth

The entrance and library illustrations are static decorative WebP images. Navy fades protect entrance navigation and process text; compact screens crop around the clinic entrance. The library interior has an ivory wash and opaque white panels to protect reading, with a stronger wash on compact screens. Neither illustration introduces canvas, a graphics runtime or scene animation controls.

Panels are flat at rest. White content, neutral sidebars, subtle borders, and selected fills provide hierarchy. The implementation has no decorative card-shadow vocabulary.

The chat input uses a state halo (`0 0 0 3px #e7eef4`) when focused. General keyboard focus is a 3px outline with a 4px offset; standard editable fields use a 2px outline with a 2px offset. The chat input itself delegates its focus treatment to the surrounding pill.

**The Flat Surface Rule.** Use borders and tonal surfaces for grouping. Reserve the existing halo for input focus rather than using it as decorative elevation.

## Shapes

The entrance uses a rounded ivory action with a 30px radius and a minimum 56px height (52px on compact screens). Its pixel-art clinic remains decorative and separate from the clinical control vocabulary.

Use softly curved rectangular controls and panels. The frontmatter radius values cover small chips, standard controls, selected rows, and larger surfaces. Patient initials and stage indicators are circular. The composer is a fully rounded field beside a circular action, rather than one enclosing rounded rectangle around both controls.

Existing owner and student messages use asymmetric bubble corners: owner (0, 10px, 10px) and student (10px, 0, 10px, 10px). These are implemented bubble shapes; the newer full-width Figma message cards are a separate concept.

## Components

### Public entrance and pixel-art clinic

The entrance keeps its two-line h1, main navigation, skip link, Explore cases actions, process sequence and teaching caveat in semantic HTML. It loads independently of the case API. The guide explains the existing conversation, reasoning and reflection flow; it does not add a new practice mode.

The user requested a static 2D pixel-art background to replace the previous 3D scene. `public/illustrations/entrance-clinic.webp` depicts a veterinary clinic at blue hour in the existing ink, slate-blue, sage and ivory palette. It is decorative, pointer-transparent and hidden from assistive technology. The central clinic entry survives mobile cropping; navy fades protect text. The entrance has no WebGL, animation loop or pause control. Asset generation provenance and the full prompt are recorded in [entrance artwork](docs/entrance-artwork.md).

### Buttons

Task actions use navy and white with a 30px radius, two-line task labels and a 36px circular arrow. Back actions use a white surface and outlined boundary. Disabled workflow actions use 0.5 opacity and a waiting cursor; keyboard focus remains visibly distinct from hover. Smaller utility controls use the same rounded, restrained palette while retaining their native behavior.

The investigation footer retains the selected outlined back / filled finish hierarchy within the shared action family. At 540px and below they stack with completion above the back action.

Workflow actions share the user-selected two-line task label, rounded 52px-minimum control and circular arrow. Primary actions are navy; back actions use a white outlined version. The shared WorkflowAction component covers consultation entry, stage navigation, investigation requests and retry. Audio and utility actions retain compact rounded controls; question suggestions retain their selection semantics. Arrow movement is disabled for reduced motion, and the history question count stays alongside its action.

### Clinical text fields

Fields use white surfaces, a contrast-tested blue-gray boundary, and the control radius. Labels remain above the field. Inputs and textareas share typography and spacing; textareas resize vertically. Phone fields use larger editable text. Preserve their accessible labels.

### Examination roadmap

The user-selected examination display places supplied findings along a horizontal route of 32px numbered markers with 24px spacing. At 900px and below the route becomes vertical. Category, title and description remain visible; the connectors express display order, not completion, normality or a prescribed clinical sequence.

### Focused differential editor

The user-selected form edits one of three ranked hypotheses at a time. A 210px tab rail sits beside a bordered editor; at 900px and below the tabs form a three-column row. Diagnosis and supporting evidence remain controlled by the attempt and survive tab changes and returning from examination. The tabs support arrow keys, Home and End. Editor padding is 22px and evidence fields have a 110px minimum height. No hypothesis, ranking recommendation or clinical evidence is prefilled.

### Case and stage navigation

Case rows use a pale selected fill, a subtle selected border, and a trailing chevron. Stage navigation separates active, upcoming, and completed steps; current steps are marked with `aria-current="step"`. Selection and completion are separate states. The compact sequence retains the active stage label while reducing inactive entries to numbers.

### Suggested questions

Suggested questions are outlined action chips with pale hover feedback and a minimum 44px target height. Suggested questions are disabled during model requests or voice listening. After a successful exchange, matching suggestions gain a small check and a quiet green receipt treatment. Matching ignores case and surrounding whitespace, including typed questions. The receipt means asked, not clinically sufficient; the question remains repeatable, and assistive text explains this. Receipts derive from the current transcript and clear when the attempt resets. Failed requests do not receive a receipt.

### Investigation requests and reports

The case-specific catalogue uses native checkboxes inside a labelled fieldset. Each ruled row includes the supplied investigation name, a discipline label, and explicit request status: “Not requested”, “Selected”, or “Report available”. Pale blue selection and a visible focus-within outline supplement the checkbox and text. Catalogue rows have an 84px minimum height, 16px padding and an 18px native checkbox; names wrap rather than truncate.

The catalogue sits beside a 252px cool-neutral request summary with a 28px gap. The summary lists the current draft with named remove actions, a navy “Request investigations” action, and “Clear selection”. At 1100px and below, the summary moves under the catalogue and places its actions in a 220px side column. At 540px and below, summary actions stack, row status moves below the discipline label, and report label/finding columns become one column. This is a scoped investigation layout, not a replacement for the consultation breakpoints.

Draft selection and released reports are separate. Removing or clearing a draft leaves released findings visible; requests submit only selected IDs without an existing report. The request action is disabled when there are no new selected investigations or while busy, and shows “Please wait…” with `aria-busy` while waiting. Busy requests disable draft controls. The existing retryable API error treatment remains available. Assessment evidence uses IDs of released reports, not the current selection draft.

Reports occupy a separate full-width section below the request area. An explicit empty state explains how to request findings. Released reports use a white, bordered sheet with an 8px radius; its neutral header identifies the patient and says “Simulated case report”. A definition list pairs each supplied investigation name and “Qualitative finding” label with the unchanged case finding, using a 1:2 reading grid and fine dividers. Report availability has a polite live status. Preserve supplied clinical content; do not add measurements, reference intervals, turnaround times or recommended tests to make the sheet appear more clinical.

### Patient record and context

The library’s signature identity places a 48px Manrope patient name at left and a 36px blue-gray initial at right, with demographics below a fine rule. Compact names use 40px. The owner statement is a dialogue bubble with a 32px role initial, an explicit owner label, and 16px prose. Its one-shot pop stops after completion. The presenting concern uses 16px text in a labelled, 1px annotation frame. The start action stays at content width, with a 48px minimum target, rounded ends, an SVG arrow, and the accepted 240ms hover/focus fill. It shows “Opening…” and aria-busy during case loading. Clinical facts, case selection, staged disclosure, retry behavior, and the shared patient-record morph remain intact.

During consultation, patient context remains an inline summary above the task. No invented photographs, dialogue, online status, rewards, or clinical claims are added. The consultation-step guide remains collapsed at the bottom of the library record.

### Conversation messages

The user-selected conversation channel is a bordered white panel with a participant header and mute control, a 340px scrollable transcript, suggested questions, and the selected rounded composer. Owner messages align left and student messages right, with 18px between turns. Each turn retains the speaker initial, explicit role label and supplied text; generated replies retain the AI-owner attribution and voice playback. Submitting a question immediately adds a temporary student turn and an owner-labelled thinking bubble inside the transcript. The spinner is contained in that bubble and stops with reduced motion. Only successful exchanges enter the accepted conversation and checklist evidence. Errors remove pending presentation while retaining typed input; reset prevents stale replies from entering another case. No timestamps, read receipts or online status are invented.

The [Figma conversation concepts](https://www.figma.com/design/2NoXaAVbVZceKd7LGJ3KBW?node-id=29-150) explore a wider transcript with owner response cards and patient context on the left. They are not the current implementation. [Desktop](https://www.figma.com/design/2NoXaAVbVZceKd7LGJ3KBW?node-id=29-150) and [mobile](https://www.figma.com/design/2NoXaAVbVZceKd7LGJ3KBW?node-id=29-256) concepts reuse the selected composer.

### Rounded chat composer

The input pill is 48px high with a 44px microphone target inside and a separate 48px navy circular send button, separated by 10px. The microphone icon is 20px and the send icon is 22px. Both are local SVG assets under `public/icons/`.

Typing and voice transcription populate the same editable question. Enter submits. Blank text, an active request, or voice listening disables send. A pending request replaces the paper-plane icon with a spinner and exposes `aria-busy`; the question remains available after an API error. Voice input has explicit listening, unsupported-browser, permission, and retry feedback.

**The Composer Continuity Rule.** Retain the selected rounded field, microphone, and separate circular paper-plane send button wherever the consultation composer appears.

### Feedback and errors

The review heading pairs with a small outlined check and “Consultation complete” acknowledgement. This marks reaching the debrief, independently of the checklist score; it makes no claim about clinical competence. It has no added animation, sound, delay, or announcement. The debrief score uses a navy summary surface with pale completion bars. Coverage points expose explanation and attributed evidence. Long unbroken quotations, source references, and analysis wrap within the feedback column without horizontal overflow. API errors use the observed warm error callout; voice errors use an inline error treatment. Document these as existing semantic states, not as decorative palette accents.

### Motion and interaction

The owner’s opening bubble pops once over 350ms and clears its animation effect on completion. It does not replay during ordinary state updates; selecting a new case creates a new opening turn. Vertical case browsing applies the user-selected 240ms focus transition to visible case buttons using the Web Animations API: opacity settles from 0.65 to 1 while a subtle 0.935px blur clears. Existing scroll effects are replaced instead of accumulated. Reduced motion retains normal scrolling and immediate message display.

The library uses `public/illustrations/library-clinic.webp`, a static 2D pixel-art clinic interior matching the entrance. The image covers the full library ground, with details at the edges and a quiet ivory wall behind the heading; compact screens crop at 65% horizontally. It is pointer-transparent and hidden from assistive technology. It depicts no patient and does not change with case selection. An ivory wash protects exposed text while opaque case tiles and the patient dossier preserve readability. The prior animal casebook, floating CSS scene, canvas, WebGL runtime and scene visibility loop are removed. Existing owner-opening, case-list and consultation-handoff motion remain. Asset provenance and the full prompt are recorded in [library artwork](docs/library-artwork.md).

Stage changes move keyboard focus to the new main heading and reset document scrolling to the top. Headings remain outside the normal Tab sequence; keyboard navigation continues into the current task controls. Focus is visibly outlined when keyboard input requires it. The library heading receives focus when returning home. Incoming chat replies leave focus and the student’s reading position alone.

Opening a case from the library uses a 420ms shared-element handoff: the patient identity band contracts into the consultation summary, the name and initial retain their own layers, and the owner’s opening statement moves into the first chat turn. The library departs over 180ms with a restrained leftward movement and blur; the consultation reveals over 320ms after 60ms. Shared snapshot contents crossfade over 160ms. The quieter palette, typography, clinical content, and selected composer remain unchanged. The handoff starts after successful case loading; it never animates API waiting or delays the data request. The rest of the page switches immediately and remains interactive.

The enhancement uses the native View Transitions API with a synchronous React commit inside its update callback. A request-version guard prevents an abandoned callback from reopening a case. Returning home or unmounting skips the transition and cleans up its temporary names; retries and later stage changes do not replay the morph. Unsupported APIs, failed transitions, hidden-tab skips, and reduced-motion preferences retain the immediate case-opening path. The patient-record handoff requires no extra animation dependency. The compact start action retains its contained 240ms fill reveal.

Most button and stage-indicator color changes use 160ms transitions. Patient changes replay the existing 220ms record reveal. Stage changes use a 160ms opacity fade without delaying interaction; this fade is suppressed during the shared record handoff. The focal exchange animates only the newly delivered student question (180ms) and owner reply (220ms, after 60ms), using short directional movement; the owner reply also uses a bounded clip reveal. Old messages remain still.

Pending owner requests expose an owner-labelled thinking bubble within the conversation log; the existing send spinner also signals the pending request. The bubble disappears when the request resolves, with no artificial post-response pause. The transcript follows new messages only when the student was near its bottom. Reading earlier messages suspends following.

With reduced motion, messages, stage content, and status dots appear immediately, the record reveal and spinner rotation do not run, and programmatic scrolling is instant. Color and focus feedback remain at 80ms. Send-button hover and press movement are removed. Content remains visible by default; no motion library or persistent GPU layer is used.

## Do's and Don'ts

### Do
- Preserve the Professional identity and the selected composer.
- Reuse existing control shapes, colors, and speaker labels.
- Keep keyboard focus, loading, disabled, voice-listening, and retry states explicit.
- Adapt the layout structurally at the observed breakpoints.
- Check implemented styles before treating a Figma concept as shipped behavior.

### Don't
- Do not restore the Warm appearance switch or serif theme.
- Do not add decorative card shadows, gradients, or new brand hues.
- Do not use proposed features or Figma-only layouts as evidence of implemented behavior.
- Do not replace patient initials with invented photographs or clinical imagery.
- Do not infer persistent sessions, online owner presence, or clinician approval from this visual system.



### Investigation clinical record

The investigation stage uses a compact clinical record layout: ruled heading, full-width catalogue, an inline request summary band, and released qualitative reports. Clinical decision follows in two columns, with the patient summary on the left and diagnosis plus management on the right. At 720px and below, fields stack in reading order. Section spacing is 24px and the patient note has a 180px minimum height. Draft selection remains separate from released reports; changing selections never clears findings. Native labelled controls and existing request actions remain available.

The investigation request uses a solid navy document button, 52px minimum height and 260px desktop width (full width on small screens), with an adjacent count badge for selected tests that have no released report. It uses a restrained 8px radius. Disabled state is pale blue-gray with readable text; clear selection remains a separate text action. Request busy, retry and draft behavior remain unchanged.

The selected clinical decision editor supersedes the two-column field layout with a numbered note sheet. Summary, diagnosis and management retain their native labels and controlled values. Labels sit beside fields on wide screens and stack below 900px; writing areas have a 130px minimum height and section padding is 22px. Numbers are field order, not validation or completion status.
