"""Safe preflight diagnostics for JARVIS on Windows and other supported desktops.

This module intentionally avoids importing the UI, audio stack, or credentials.
It reports dependency presence and machine constraints without printing secrets.
Run with: python scripts/jarvis_diagnostics.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CORE_MODULES = {
    "PyQt6": "PyQt6",
    "NumPy": "numpy",
    "sounddevice": "sounddevice",
    "Gemini SDK": "google.genai",
    "psutil": "psutil",
}

OPTIONAL_MODULES = {
    "Playwright": "playwright",
    "FastAPI dashboard": "fastapi",
    "PDF reader": "pdfplumber",
    "DOCX reader": "docx",
    "Wake-word engine": "openwakeword",
}


def _available(module_name: str) -> bool:
    try:
        return importlib.util.find_spec(module_name) is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        return False


def collect_diagnostics(root: Path = ROOT) -> dict:
    """Collect a JSON-serializable report; never reads or returns secret values."""
    try:
        import psutil  # optional at diagnostic time
        memory_gb = round(psutil.virtual_memory().total / (1024 ** 3), 2)
    except Exception:
        memory_gb = None

    try:
        disk_gb = round(shutil.disk_usage(root).free / (1024 ** 3), 2)
    except OSError:
        disk_gb = None

    config_file = root / "config" / "api_keys.json"
    config_present = config_file.is_file()
    api_key_configured = False
    if config_present:
        # Only report a boolean. Never return or print the contents.
        try:
            data = json.loads(config_file.read_text(encoding="utf-8"))
            api_key_configured = bool(
                isinstance(data, dict)
                and any(str(value).strip() for key, value in data.items()
                        if "key" in str(key).lower() and isinstance(value, str))
            )
        except (OSError, ValueError, UnicodeError):
            pass

    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "python_supported": sys.version_info >= (3, 11),
        "architecture_bits": struct.calcsize("P") * 8,
        "ram_gb": memory_gb,
        "free_disk_gb": disk_gb,
        "core_dependencies": {
            name: _available(module) for name, module in CORE_MODULES.items()
        },
        "optional_dependencies": {
            name: _available(module) for name, module in OPTIONAL_MODULES.items()
        },
        "gemini_config_file_present": config_present,
        "gemini_key_configured": api_key_configured,
        "recommendations": _recommendations(
            memory_gb, disk_gb, sys.version_info >= (3, 11),
            {name: _available(module) for name, module in CORE_MODULES.items()},
        ),
    }


def _recommendations(memory_gb, disk_gb, python_supported, core):
    notes = []
    if not python_supported:
        notes.append("Install Python 3.11 or newer in a 64-bit build.")
    if struct.calcsize("P") * 8 != 64:
        notes.append("Install 64-bit Python; the project targets 64-bit systems.")
    missing = [name for name, present in core.items() if not present]
    if missing:
        notes.append("Install the lightweight profile; missing core packages: "
                     + ", ".join(missing) + ".")
    if memory_gb is not None and memory_gb <= 4.5:
        notes.append("Low-memory system: close browsers and other heavy apps; "
                     "start with push-to-talk and keep optional features disabled.")
    if disk_gb is not None and disk_gb < 3:
        notes.append("Less than 3 GB free disk space; free space before installing.")
    if not notes:
        notes.append("No obvious preflight blockers detected. Hardware and live API "
                     "connectivity still require a real test.")
    return notes


def main() -> int:
    report = collect_diagnostics()
    print("JARVIS system diagnostics")
    print("=" * 28)
    print(f"Platform: {report['platform']}")
    print(f"Python: {report['python']} ({report['architecture_bits']}-bit)")
    print(f"RAM: {report['ram_gb'] if report['ram_gb'] is not None else 'unknown'} GB")
    print(f"Free disk: {report['free_disk_gb'] if report['free_disk_gb'] is not None else 'unknown'} GB")
    print("\nCore dependencies:")
    for name, present in report["core_dependencies"].items():
        print(f"  {'OK' if present else 'MISSING'}  {name}")
    print("\nOptional dependencies:")
    for name, present in report["optional_dependencies"].items():
        print(f"  {'installed' if present else 'not installed'}  {name}")
    print("\nGemini configuration:")
    print(f"  Config file present: {'yes' if report['gemini_config_file_present'] else 'no'}")
    print(f"  Key configured: {'yes' if report['gemini_key_configured'] else 'no'}")
    print("\nRecommendations:")
    for note in report["recommendations"]:
        print(f"  - {note}")
    print("\nNo API key or credential value is displayed.")
    return 0 if report["python_supported"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
