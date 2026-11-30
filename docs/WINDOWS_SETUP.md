# MARK LIV — Windows Setup

This guide is for the personal MARK LIV development branch. The GitHub repository
is still named `Mark-LVII`; the branch containing these changes is
`mark-liv/development`.

## 1. Install prerequisites

- Windows 10 or 11
- Git for Windows
- Python 3.11, 3.12, or 3.13 (Python 3.11 is a conservative starting point)
- A working microphone and speakers for voice interaction

Do not run MARK LIV as Administrator for ordinary use.

## 2. Clone the personal fork

Open PowerShell:

```powershell
git clone https://github.com/hishedabdulhadi/Mark-LVII.git
cd Mark-LVII
git checkout mark-liv/development
```

## 3. Create an isolated Python environment

The example below uses Python 3.11. If you installed another supported version,
replace `3.11` with `3.12` or `3.13`.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If PowerShell blocks environment activation, allow it for this terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 4. Install application dependencies

```powershell
python setup.py
```

The setup script installs dependencies for the detected operating system and
the browser automation components. Let it finish before launching the app.

## 5. First launch and credentials

```powershell
python main.py
```

On the Gemini engine, follow the first-launch setup to enter your Gemini API key.
It is stored locally in `config/api_keys.json`; that file is excluded from Git.
Never commit it, paste it into a plugin, or share it in screenshots or logs.

A local provider configuration can be selected from the app's Engine & Providers
settings if you do not want to use a hosted Gemini engine.

## 6. Phone dashboard

Open Remote Control in the desktop app and use its pairing QR code or session
key. The phone dashboard includes a **REVOKE** control that ends remembered
phone pairings and their other active sessions.

**Transport warning:** HTTPS is optional in the inherited project. If
`dashboard_https` is not enabled and valid local certificates are not present,
the dashboard may use plain HTTP. Do not use that mode on public or untrusted
networks, do not port-forward the dashboard to the internet, and keep the phone
and PC on a trusted private network. The dashboard's encrypted command payload
is not a substitute for HTTPS transport protection.

## 7. Security basics

- Keep Windows Defender Firewall enabled.
- Do not expose dashboard ports 8000/8001 to the public internet.
- Do not run the assistant elevated unless a specific task truly requires it.
- Only install third-party plugins whose full Python source you have reviewed.
  Disabling a plugin in the UI does not prevent its import-time code from running.
- Back up `config/api_keys.json` securely if you need to preserve provider settings.
- Use the dashboard REVOKE control if a paired phone is lost or no longer trusted.

See [Plugin Security](PLUGIN_SECURITY.md) and [the Security Review](SECURITY_REVIEW.md)
for the current limitations and planned hardening work.

## 8. Validation status

The 18-test baseline regression suite has passed in GitHub Actions on Windows and
Ubuntu for Python 3.11–3.13. One additional default-identity test was added after
that run and is awaiting final CI. This does not replace testing the actual
microphone, speakers, Windows permissions, firewall prompts, or a real phone on
your network.
