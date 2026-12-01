# JARVIS — Windows Setup

This guide is for the personal JARVIS development branch. The GitHub repository
is still named `Mark-LVII`; the branch containing these changes is
`mark-liv/development`.

## 1. Install prerequisites

- Windows 10 or 11
- Git for Windows
- Python 3.11, 3.12, or 3.13 (Python 3.11 is a conservative starting point)
- A working microphone and speakers for voice interaction

Do not run JARVIS as Administrator for ordinary use.

## 2. Clone the personal fork

Open PowerShell:

```powershell
git clone https://github.com/hishedabdulhadi/Mark-LVII.git
cd Mark-LVII
git checkout mark-liv/development
```

You can also run `setup_jarvis_windows.bat` from the cloned folder to create the local Python environment, install the lightweight profile, and run diagnostics. After setup, launch with `Start-JARVIS.bat`.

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

For a PC with limited memory (including 4 GB RAM), start with the lightweight
profile:

```powershell
python setup.py --profile lightweight
```

This installs the core desktop, microphone, and Gemini cloud stack. It skips
optional browser automation, browser downloads, document extras, and phone
dashboard dependencies to reduce the initial installation footprint. Those
features remain unavailable until their dependencies are added.

**Important:** this profile reduces what gets downloaded and installed; it does
not guarantee a particular RAM footprint or make every optional feature work.
Screen capture, browser automation, phone dashboard, document extras, and
optional integrations need their corresponding packages. On a 4 GB PC, close
other memory-heavy applications before launching JARVIS. Use push-to-talk first;
enable the optional wake-word model only after the basic voice session is stable.

When you later want the full integration set, run:

```powershell
python setup.py --profile standard
```

The standard profile installs the complete dependency list and Playwright
browsers. Neither profile requires running JARVIS as Administrator.

## 5. Preflight check

Before the first launch, run the dependency-free diagnostics script:

```powershell
python scripts/jarvis_diagnostics.py
```

It reports Python architecture/version, available RAM and disk space, core and optional dependency presence, and whether the Gemini key is configured. It never prints the key itself. A clean preflight is not proof that the microphone, speakers, API connectivity, or desktop automation work; those need a live test.

## 6. First launch and credentials

```powershell
python main.py
```

On the Gemini engine, follow the first-launch setup to enter your Gemini API key.
It is stored locally in `config/api_keys.json`; that file is excluded from Git.
Never commit it, paste it into a plugin, or share it in screenshots or logs.

A local provider configuration can be selected from the app's Engine & Providers
settings if you do not want to use a hosted Gemini engine.

## 7. Phone dashboard

Open Remote Control in the desktop app and use its pairing QR code or session
key. The phone dashboard includes a **REVOKE** control that ends remembered
phone pairings and their other active sessions.

**Transport warning:** HTTPS is optional in the inherited project. If
`dashboard_https` is not enabled and valid local certificates are not present,
the dashboard may use plain HTTP. Do not use that mode on public or untrusted
networks, do not port-forward the dashboard to the internet, and keep the phone
and PC on a trusted private network. The dashboard's encrypted command payload
is not a substitute for HTTPS transport protection.

## 8. Security basics

- Keep Windows Defender Firewall enabled.
- Do not expose dashboard ports 8000/8001 to the public internet.
- Do not run the assistant elevated unless a specific task truly requires it.
- Only install third-party plugins whose full Python source you have reviewed.
  Disabling a plugin in the UI does not prevent its import-time code from running.
- Back up `config/api_keys.json` securely if you need to preserve provider settings.
- Use the dashboard REVOKE control if a paired phone is lost or no longer trusted.

See [Plugin Security](PLUGIN_SECURITY.md) and [the Security Review](SECURITY_REVIEW.md)
for the current limitations and planned hardening work.

## 9. Validation status

The current development commit has passed the configured GitHub Actions matrix. The suite includes the security, installer, and preflight-diagnostics tests. This does not replace testing the actual microphone, speakers, Windows permissions, firewall prompts, or a real phone on your network.
