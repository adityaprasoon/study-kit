"""Read-only tool probes. Never installs tools or changes the environment.

Probe kinds: which (PATH + platform prefixes), powershell-command,
powershell-helper (Windows PowerShell 5.1 + bundled skill helper).
Non-Windows hosts report Windows-only candidates as unavailable without
executing anything.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from studykit.tooling.manifest import current_platform

HELPER_RELPATHS = (
    ".github/skills/teach-me/scripts/course-prep-windows.ps1",
    ".claude/skills/teach-me/scripts/course-prep-windows.ps1",
)


def _powershell_exe() -> str | None:
    return shutil.which("powershell") or shutil.which("powershell.exe")


def _run_powershell(script: str) -> str | None:
    exe = _powershell_exe()
    if exe is None:
        return None
    try:
        proc = subprocess.run(
            [exe, "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, text=True, timeout=30, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    out = proc.stdout.strip()
    return out or None


def _helper_path(root: Path) -> str | None:
    for rel in HELPER_RELPATHS:
        p = root / rel
        if p.is_file():
            return str(p)
    return None


def probe_candidate(candidate: dict, manifest: dict, root: Path) -> dict:
    """Return {tool, available, access?, note?} for one candidate."""
    result = {"tool": candidate["tool"], "available": False}
    if candidate.get("note"):
        result["note"] = candidate["note"]
    kind = candidate["probe"]
    names = candidate.get("names", [candidate["tool"]])

    if kind == "which":
        search_dirs = manifest.get("extra_prefixes", []) if current_platform() == "macos" else []
        for name in names:
            found = shutil.which(name)
            if found is None:
                for prefix in search_dirs:
                    p = Path(prefix) / name
                    if p.is_file():
                        found = str(p)
                        break
            if found:
                result.update(available=True, access=found)
                break
    elif kind == "powershell-command" and current_platform() == "windows":
        for name in names:
            found = _run_powershell(f"(Get-Command {name} -ErrorAction SilentlyContinue).Source")
            if found:
                result.update(available=True, access=f"powershell {name}")
                break
    elif kind == "powershell-helper" and current_platform() == "windows" and _powershell_exe():
        helper = _helper_path(root)
        if helper:
            result.update(
                available=True,
                access=f"powershell.exe -File \"{helper}\" -Mode {candidate['mode']}",
            )
    return result


def probe_all(manifest: dict, root: Path, preferences: dict[str, str] | None = None) -> dict:
    """Probe every capability; preferences reorder candidates (FR-022)."""
    preferences = preferences or {}
    capabilities = {}
    for cap_name, cap_def in manifest["capabilities"].items():
        candidates = list(cap_def["candidates"])
        preferred = preferences.get(cap_name)
        if preferred:
            candidates.sort(key=lambda c: 0 if c["tool"] == preferred else 1)
        results = [probe_candidate(c, manifest, root) for c in candidates]
        resolved = next((r for r in results if r["available"]), None)
        record = {
            "resolved_tool": resolved["tool"] if resolved else None,
            "access": resolved.get("access") if resolved else None,
            "candidates": results,
        }
        if resolved is None and cap_def.get("suggestion"):
            record["suggestion"] = cap_def["suggestion"]
        capabilities[cap_name] = record
    return capabilities
