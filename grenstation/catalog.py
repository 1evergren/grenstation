"""Scan channel folders (drag-and-drop) into a catalog with durations."""
from __future__ import annotations
import json, re, subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from .config import ROOT, Channel

VIDEO_EXTS = {".mp4", ".mkv", ".webm", ".mov", ".m4v", ".avi"}

@dataclass
class Entry:
    title: str
    path: str
    duration: float

def pretty_title(path: Path) -> str:
    name = re.sub(r"[_-]+", " ", path.stem).strip()
    return re.sub(r"\s+", " ", name).title() or path.stem

def probe_duration(path: Path) -> float:
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, timeout=30)
        return max(1.0, float(out.stdout.strip()))
    except Exception:
        return 1800.0  # fallback half hour if ffprobe missing/unreadable

def scan_channel(channel: Channel, root: Path = ROOT, duration_fn=probe_duration) -> list[Entry]:
    folder = root / channel.folder
    if not folder.exists():
        return []
    files = sorted(p for p in folder.rglob("*")
                   if p.is_file() and p.suffix.lower() in VIDEO_EXTS)
    return [Entry(pretty_title(p), str(p), float(duration_fn(p))) for p in files]

def rebuild(channels: list[Channel], root: Path = ROOT, duration_fn=probe_duration) -> dict:
    catalog = {str(c.number): [asdict(e) for e in scan_channel(c, root, duration_fn)]
               for c in channels}
    (root / "runtime").mkdir(exist_ok=True)
    (root / "runtime" / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n")
    return catalog

def load_catalog(root: Path = ROOT) -> dict:
    p = root / "runtime" / "catalog.json"
    return json.loads(p.read_text()) if p.exists() else {}
