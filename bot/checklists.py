"""
checklists.py — Checklist loader for ClaudeWhatsApp
Place at: /Volumes/MyDrive/HomeHub/bot/checklists.py

Loads, lists, and formats JSON checklists from the checklists/ directory.
"""

import json
import logging
from pathlib import Path

log = logging.getLogger("homehub.checklists")


def get_checklist_dir() -> Path:
    import os
    base = os.environ.get("BASE_DIR", "/Volumes/MyDrive/HomeHub")
    return Path(base) / "checklists"


def list_available() -> list[str]:
    """Return names of all available checklists (without .json extension)."""
    d = get_checklist_dir()
    if not d.exists():
        return []
    return sorted([p.stem for p in d.glob("*.json")])


def load(name: str) -> dict | None:
    """
    Load a checklist by name. Tries exact match first, then fuzzy.
    Returns the parsed dict or None if not found.
    """
    d = get_checklist_dir()
    name_normalised = name.lower().replace(" ", "_")

    # Exact match
    exact = d / f"{name_normalised}.json"
    if exact.exists():
        return _read(exact)

    # Fuzzy match — find first file whose stem contains the search term
    for p in d.glob("*.json"):
        if name_normalised in p.stem or p.stem in name_normalised:
            return _read(p)

    log.warning(f"Checklist not found: {name}")
    return None


def _read(path: Path) -> dict | None:
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        log.info(f"Loaded checklist: {path.name}")
        return data
    except Exception as e:
        log.error(f"Failed to read checklist {path}: {e}")
        return None


def format_for_whatsapp(checklist: dict) -> str:
    """
    Format a checklist dict into a WhatsApp-friendly message string.

    Example output:
        📋 *Weekly Routine*
          ☑️ Vacuum & mop
          ⬜ Change bed sheets
          ⬜ Water the plants
    """
    title = checklist.get("title", "Checklist")
    items = checklist.get("items", [])

    lines = [f"📋 *{title}*"]
    done_count = 0

    for item in items:
        tick = "☑️" if item.get("done") else "⬜"
        label = item.get("label", "")
        owner = f"  _{item['owner']}_" if item.get("owner") else ""
        lines.append(f"  {tick} {label}{owner}")
        if item.get("done"):
            done_count += 1

    total = len(items)
    remaining = total - done_count
    lines.append(f"\n_{remaining} of {total} remaining_")

    return "\n".join(lines)


def format_available_list() -> str:
    """Return a formatted string listing all available checklists."""
    available = list_available()
    if not available:
        return "No checklists found. Add a .json file to your checklists/ folder."
    names = ", ".join(f"`{n.replace('_', ' ')}`" for n in available)
    return f"Available checklists: {names}"
