# JARVIS Test Guide

## Dashboard security regression tests

The focused dashboard tests do not launch a network listener, access a microphone,
or call an AI provider. They exercise FastAPI routes using an in-process client.
For Windows installation and device setup, see [Windows Setup](WINDOWS_SETUP.md).

Install the small test dependency set:

```bash
python -m pip install fastapi "uvicorn[standard]" cryptography python-multipart httpx
```

Run:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Coverage includes paired-device reconnection and expiry, individual and global
device revocation, authentication enforcement, duplicate upload names, and
oversized-upload cleanup. A second suite checks path traversal/symlink boundaries,
undo-stack behavior, and the human confirmation gate.

**Latest CI result:** GitHub Actions run [#46509176723](https://github.com/hishedabdulhadi/Mark-LVII/actions/runs/46509176723)
passed all 18 tests on every combination of Python 3.11, 3.12, and 3.13 on both Ubuntu and Windows (108 successful test executions total). The run also passed Node.js syntax checks for both dashboard pages. The JARVIS default-identity regression test and matching desktop default-name changes were added after that run and await a final CI execution. A Python bytecode-compile step has also been added to the workflow and awaits that run. Physical microphone/speaker and real-phone testing remain outstanding.

## Existing project checks

The repository also contains these checks:

```bash
python -m providers._tests
python -m core.code_checks
```

They exercise broader application paths and may require the full application
dependency set. Run them in a clean supported Python environment and record the
actual output; do not treat the existence of a test command as a passing result.

## Hardware validation still required

On a real Windows machine, verify first-run installation, microphone and speaker
selection, push-to-talk, wake-word behavior, firewall prompts, HTTPS certificate
trust on a phone, device pairing/revocation, and safe computer actions. The CI
workflow cannot certify physical devices or Windows desktop integration.
