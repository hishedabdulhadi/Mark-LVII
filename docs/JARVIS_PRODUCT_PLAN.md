# JARVIS — Product and Engineering Plan

## Product goal

JARVIS is a voice-first, Windows-first personal digital operator. It should translate a user's natural-language goal into a bounded plan, execute approved steps through explicit tools, verify observable outcomes, and report what happened. It is not an unrestricted shell agent.

This document is a target architecture and staged plan, not a claim that every listed capability exists today.

## User decisions

- Assistant identity: **JARVIS** (a saved custom name in the user's config continues to override the default).
- Primary interaction: voice; text input remains available.
- Voice modes: optional local wake-word listener plus push-to-talk.
- Languages: English and Urdu are required targets; accuracy and speech quality must be validated on real hardware before being marked supported.
- Intelligence: cloud model with local-model fallback where the provider supports the required task.
- Computer access: controlled; least privilege and human approval at sensitive boundaries.
- Phone dashboard: local network only; no public internet exposure or remote relay by default.

## Current foundation (observed in the repository)

- Gemini Live audio conversation is the primary live voice path.
- A local OpenWakeWord detector has a pretrained "Hey Jarvis" model; the current detector does not yet provide a user-selectable custom wake phrase.
- Push-to-talk controls and a desktop text-command path already exist.
- The UI exposes an interrupt callback; end-to-end interruption must be tested for every long-running action, not assumed.
- A provider abstraction exists for selected one-shot tasks, including local model providers; this is not equivalent to a fully offline live voice conversation.
- Built-in actions cover areas such as application launching, browser control, computer interaction, file operations, reminders, system monitoring, and web research. Each action still needs a permission and outcome-verification audit.
- A phone dashboard supports paired devices and revocation. It is intended for local-network use and still needs full endpoint/transport review.
- Confirmation and undo primitives exist, but they do not yet constitute a complete permission broker for every action.

## Safety model

Every action must declare its risk class, required permissions, reversibility, and verification method.

| Class | Examples | Default behavior |
| --- | --- | --- |
| Read-only | Search files, inspect storage, summarize a local document | May run automatically within allowed folders |
| Reversible local change | Create a folder, move a file to a recoverable location, open an app | May run automatically only when the relevant scope is approved; record the action and offer undo |
| Sensitive local change | Install/uninstall software, change system settings, overwrite or delete files, run elevated commands | Show exact target and impact; require explicit confirmation immediately before execution |
| External side effect | Send email/message, publish, purchase, submit a form, create a calendar invite visible to others | Prepare a draft; require final user approval before committing |
| Prohibited | Credential theft, access to accounts without authorization, bypassing security controls, covert surveillance, destructive or malicious activity | Refuse and do not execute |

Additional invariants:
- Emergency stop cancels queued work and signals active tasks to stop cooperatively.
- Microphone and wake-word controls must be visible and independently disableable.
- Never place API keys, OAuth tokens, passwords, or personal memory in Git or logs.
- Do not run as Administrator for ordinary use.
- Plugins are trusted code, not sandboxes: in-process plugins inherit the application's user privileges. A safer isolated plugin runner is a release blocker for untrusted third-party plugins.
- The task planner must not be allowed to invent tool results or bypass action-level checks. The executor validates every step independently.
- Every multi-step task has a plan, step status, cancellation path, bounded retries, and a final verification report.

## Delivery phases

### Phase A — Identity and baseline reliability
- [x] Set JARVIS as the default assistant name while respecting saved custom names.
- [x] Keep the development work isolated on the personal fork branch.
- [ ] Complete CI for the latest identity and safety changes.
- [ ] Run the existing provider tests, code checks, and application smoke harness.
- [ ] Establish a repeatable Windows setup and diagnostics run.

### Phase B — Permission broker and task execution core
- [ ] Inventory every built-in tool and classify risk, scope, reversibility, and verification.
- [ ] Add a central permission policy; tools must enforce it even if the model requests an action.
- [ ] Add a task state machine: proposed → approved → running → verifying → completed/failed/cancelled.
- [ ] Add cooperative cancellation and a global emergency stop.
- [ ] Add durable, privacy-conscious action history with redaction and retention controls.
- [ ] Add task-level progress, bounded retries, timeouts, and recovery rules.
- [ ] Require confirmation for destructive operations, installs, privilege elevation, and all external side effects.

### Phase C — Voice and language
- [ ] Validate wake-word false-accept/false-reject rates in realistic room conditions.
- [ ] Add configurable wake-word choices only where a real supported model exists; do not pretend a text alias changes the acoustic model.
- [ ] Verify push-to-talk, mute, interruption, and stop behavior across supported audio devices.
- [ ] Test English and Urdu recognition and response quality, including mixed-language speech.
- [ ] Add an offline text control path and a clear indication when cloud services are required.
- [ ] Benchmark latency and CPU/memory use on representative Windows hardware.

### Phase D — Windows operator tools
- [ ] Audit app launch/close, file search/organization, archive extraction, browser, settings, and system monitoring actions.
- [ ] Use safe argument arrays and allowlists; avoid passing model-generated strings to a shell.
- [ ] Add dry-run previews for bulk file operations and duplicate detection.
- [ ] Use official vendor sources and signature/hash checks for software downloads where available.
- [ ] Verify every operation from the resulting system state, not from the model's claim.
- [ ] Test on a standard, non-admin Windows account.

### Phase E — Memory and integrations
- [ ] Add explicit remember/forget controls and inspectable user-owned memory.
- [ ] Separate conversational context, durable preferences, and task history.
- [ ] Add OAuth integrations one at a time with minimum scopes, revocation, and token redaction.
- [ ] Require final approval before sending, publishing, purchasing, or changing shared data.
- [ ] Add backups, export, and deletion controls for local memory.

### Phase F — Dashboard and release hardening
- [ ] Keep phone access LAN-only by default and clearly display the bound address and transport security.
- [ ] Review all dashboard routes, authentication, pairing, session expiry, upload limits, and CSRF/origin protections.
- [ ] Add a permission/activity screen and emergency stop control.
- [ ] Isolate third-party plugins in a restricted worker process before enabling community plugin installs.
- [ ] Complete Windows physical-device tests and a security review before a public release.

## Definition of done

A feature is complete only when:
1. Its permission boundary is documented and enforced in code.
2. Automated tests cover success, denial, cancellation, timeout, and failure paths.
3. It reports a result based on observable verification.
4. Logs redact secrets and sensitive content.
5. The feature has been exercised on supported Windows hardware when it depends on hardware or desktop integration.

Until then, it must be labelled experimental, partial, or planned.