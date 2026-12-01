# JARVIS — Development Roadmap

JARVIS is an independent development line based on the upstream Mark-LVII project. Upstream remains untouched; changes belong on `mark-liv/development` until reviewed.

See [JARVIS Product and Engineering Plan](JARVIS_PRODUCT_PLAN.md) for the target architecture, current foundation, safety model, and detailed acceptance criteria.

## Principles

- Local-first where practical; disclose every network dependency.
- Human approval for irreversible or high-impact actions.
- Undo for reversible actions wherever feasible.
- Least privilege: do not run elevated unless a specific user-approved feature requires it.
- No secrets, personal memory, OAuth tokens, or linked-device sessions in Git.
- Every security-sensitive change gets tests before it is enabled by default.

## Milestones

### 0 — Fork and branch
- [x] Confirm the personal repository.
- [x] Create `mark-liv/development`.
- [x] Preserve the upstream repository.

### 1 — Baseline and security review
- [x] Inspect the main architecture and key safety modules.
- [x] Record initial dashboard, credential-storage, and upload findings.
- [ ] Complete source audit of agent execution, plugins, and all dashboard routes.
- [ ] Run existing provider tests and establish a full application baseline (dashboard/safety CI passes).

### 2 — Security and reliability
- [x] Add dashboard auth/device-token lifecycle regression tests.
- [x] Add 30-day device-token expiry, individual revocation, and revoke-all session invalidation.
- [ ] Make dashboard transport security status explicit and test HTTP/HTTPS modes.
- [x] Make upload filename allocation collision-safe with exclusive file creation.
- [ ] Add adversarial tests for concurrent uploads, oversize uploads, and interrupted transfers.
- [x] Add automated path-safety and confirmation/undo regression tests (execution pending).
- [ ] Review command execution and privilege boundaries.
- [ ] Redesign third-party plugin loading: explicit trust approval, metadata-only discovery, and OS-restricted worker isolation.

### 3 — JARVIS identity and Windows experience
- [ ] Standardize product naming, setup instructions, and application metadata.
- [ ] Verify Python version and dependency installation on Windows.
- [ ] Add first-run diagnostics for microphone, speaker, API configuration, and permissions.
- [ ] Add a clear emergency stop and permission dashboard. (A phone-dashboard control to revoke all paired devices is now available.)

### 4 — Assistant capabilities
- [ ] Improve voice interaction and wake-word reliability.
- [ ] Add user-approved computer-control workflows.
- [ ] Improve memory controls and transparent retention.
- [ ] Add integrations incrementally with per-plugin permissions.

### 5 — Release readiness
- [x] Add dashboard security CI matrix for Python 3.11–3.13 on Ubuntu and Windows; the six-job run passed all 18 tests per job and dashboard JavaScript syntax checks. A newly added default-identity test awaits final CI.
- [ ] Windows end-to-end test checklist.
- [ ] Security review of all exposed network endpoints.
- [ ] Document installation, backup, recovery, privacy, and troubleshooting.
- [ ] Tag a version only after the release checklist passes.

## Current status

The fork and development branch exist. Upload collision handling and paired-device lifecycle controls have been improved; focused dashboard and safety tests pass on Python 3.11, 3.12, and 3.13 across Ubuntu and Windows CI (18 tests per combination). The broader source audit and physical Windows/hardware validation are incomplete, and the current branch is not a release-ready build.
