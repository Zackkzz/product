# Agent skills

## Product

- The Product spec can be found in `project_proposal.md`

## Spec

## Tech Stack

under discussion

## Issue tracker

Track issues and specs in GitHub Issues for `Zackkzz/clients_database`. Before reading or publishing tickets, read `docs/agents/issue-tracker.md`.

## Triage labels

Use the five default triage labels. Before triaging issues, read `docs/agents/triage-labels.md`.

## Domain docs

Use a single-context layout: root `GLOSSARY.md` and `docs/adr/`. Before exploring the codebase, read `docs/agents/domain.md`.

## Safety

- Never commit API keys.

## Coding Conventions

- add explanation comments for unfamiliar patterns or code.
- Use TypeScript for new application code.
- Prefer named exports for reusable modules.
- Use existing error classes and response helpers.
- Do not introduce a new state-management library.
- Keep public functions documented when behavior is not obvious.
- Do not add a production dependency without explaining why the existing stack is insufficient.
- Ask questions if you are confused. Do not assume.

## Git Workflow

- Do not commit, push, merge, or force-push without approval.
- Do not include unrelated formatting changes.
- Keep migrations and generated files in the same change as the code that requires them.
- Summarize user-visible behavior and validation in the pull request.

## Completion Report

After completing a task, report:

- Summary of the behavior changed
- Modified files
- Important implementation decisions
- Commands executed
- Test and build results
- Acceptance criteria status
- Assumptions
- Known limitations
- Remaining risks
