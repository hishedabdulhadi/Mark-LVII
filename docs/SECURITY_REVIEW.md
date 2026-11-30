# MARK LIV — Initial Security Review

**Review date:** 2026-12-01  
**Target branch:** `mark-liv/development`  
**Scope:** Focused source review of configuration storage, file operations, confirmation/undo, wake-word handling, and the remote dashboard. This is an initial review, not a complete security audit or runtime test.

## Executive summary

The inherited project already has several useful safeguards: sensitive runtime files are excluded by `.gitignore`; irreversible actions use a UI-mediated confirmation queue; reversible actions can register undo callbacks; file operations resolve paths and restrict them to the current user's home directory; dashboard login attempts are throttled and access tokens expire.

There are also areas that need attention before MARK LIV should be trusted with broad computer control or exposed beyond a private LAN.

## Findings

### High priority — dashboard transport can fall back to plaintext HTTP

- `dashboard/server.py` defaults HTTPS off unless `dashboard_https` is enabled in `config/api_keys.json`.
- If certificate generation fails, the code explicitly reports that it will serve plain HTTP.
- In that mode, the source comments acknowledge that browser Web Crypto is unavailable and commands can travel over the local network in clear text.
- The top-level module description still describes HTTPS as mandatory, which no longer matches the implementation.

**Risk:** Commands and authentication material may be observable to another device on the same network when the dashboard is used over HTTP.

**Planned action:** Make the transport state unmistakable in the UI and startup logs; evaluate a secure default and a fail-closed option. Do not silently change the existing remote-access behavior until compatibility and pairing flows have tests.

### High priority — persistent paired-device tokens need lifecycle review

- QR pairing stores a random device token in browser local storage. Device tokens now expire after 30 days; each issued bearer token expires after 12 hours.
- `/api/device-login` rejects and removes expired device tokens.
- `/api/revoke-device` revokes one paired browser and all live sessions linked to it. `/api/revoke-devices` revokes all paired devices and their sessions while retaining the calling administrator session.
- Device records remain in memory, so a server restart invalidates remembered pairings and requires a new QR scan.

**Remaining risk:** The device-token registry is process-local, and the dashboard has no device inventory UI yet. A stolen device token remains usable until its 30-day expiry or explicit revocation.

### High priority — third-party plugins execute with full user-level privileges

- `core/plugin_loader.py` imports Python plugin files during discovery; module-level code therefore runs in the assistant process.
- Plugin enablement is checked for tool declarations and invocation, but it is not checked before import. A plugin marked disabled can still execute import-time code.
- Plugin handlers run in-process and inherit MARK LIV's filesystem, network, process, and account permissions.

**Risk:** A malicious or compromised community plugin can act as the logged-in user. The UI's disable switch is not a security boundary.

**Mitigation now:** Added a prominent warning to the README and `docs/PLUGIN_SECURITY.md`. Install only reviewed, trusted plugins and run MARK LIV without administrator/root privileges.

**Required architectural fix:** Separate plugin metadata from execution, require explicit trust approval before importing third-party code, and move plugin execution behind OS-restricted process isolation and permissioned IPC. A normal subprocess alone is not a sandbox.

### Medium priority — API keys are stored as plaintext JSON

- `memory/config_manager.py` stores configuration in `config/api_keys.json`.
- `.gitignore` excludes this file, which prevents accidental commits in normal Git workflows, but does not encrypt it on disk.

**Risk:** Other processes or users with access to the account's files may read provider credentials.

**Planned action:** Consider Windows Credential Manager / OS keychain integration with a documented fallback. Never migrate or delete existing credentials without a backup and explicit user-visible behavior.

### Medium priority — dashboard upload behavior needs adversarial tests

- The upload route sanitizes filenames, streams data, and enforces a configured maximum size.
- The previous existence-check followed by a normal write could race: simultaneous uploads with the same filename could select and truncate the same destination.
- The route now uses exclusive file creation and only removes an oversized file when that request created it.

**Remaining risk:** Concurrent same-name uploads, oversize uploads, interrupted uploads, and platform-specific filesystem behavior still need automated tests.

### Positive controls observed

- `.gitignore` excludes API keys, TLS private keys/certificates, WhatsApp sessions, OAuth tokens/client secrets, environment files, and local memory databases.
- `core/confirm.py` stores a pending callable inside the process and only runs it after a UI confirmation callback; it times out pending confirmations.
- `core/undo.py` provides a bounded, lock-protected undo stack.
- `actions/file_controller.py` resolves paths before checking they are inside the home directory and uses the OS trash rather than permanent deletion.
- `core/wake_word.py` performs inference in a background thread and describes the wake-word audio path as local after the one-time model download.
- Third-party plugin execution risks and safe-install guidance are now disclosed in the README and `docs/PLUGIN_SECURITY.md`.

## Changes made on the development branch

- Dashboard upload destination creation is now atomic with exclusive file creation, preventing same-name uploads from overwriting one another during a race.
- Incomplete and oversized upload cleanup is scoped to the file created by that request, including write failures and task cancellation.
- Persistent paired-device tokens now expire after 30 days; expired tokens are rejected and removed.
- Added individual device revocation and ensured it ends all live sessions belonging to that device. Revoke-all also clears live paired-device sessions while preserving the administrator session.
- Added a confirmation-protected REVOKE control to the phone dashboard; it clears the current browser's remembered pairing after the server revokes paired devices.
- Added focused in-process dashboard regression tests and a GitHub Actions matrix for Python 3.11–3.13.
- Added regression tests for file path containment (including symlink escape), undo-stack behavior, and confirmation-gate accept/cancel/expiry.

## Validation status

- Source inspection: partial, as listed above.
- Focused dashboard and safety regression tests: 18/18 passed on Python 3.11, 3.12, and 3.13 on both Ubuntu and Windows in GitHub Actions run [#46509176723](https://github.com/hishedabdulhadi/Mark-LVII/actions/runs/46509176723); inline dashboard JavaScript syntax checks also passed on all six jobs. The default MARK LIV identity regression test was added after this run and awaits final CI. Full provider/app checks remain unrun.
- Windows runtime, microphone, speaker, firewall, and real dashboard pairing tests: not run.
- No claim is made that the application is production-secure.

## Immediate next engineering tasks

1. Run the new dashboard regression suite in GitHub Actions and address any failures.
2. Add adversarial concurrent-upload, interrupted-transfer, and HTTP/HTTPS transport-mode tests.
3. Add configuration secret-storage abstraction with backward-compatible migration.
4. Run the existing provider tests and smoke harness in a clean Python 3.11–3.13 environment.
5. Complete the agent/plugin/command-execution audit and test Windows installation and device control.
