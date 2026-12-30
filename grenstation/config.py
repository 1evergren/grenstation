"""GrenStation channel configuration. Original code, MIT licensed."""
from __future__ import annotations
import json, os, re
from dataclasses import asdict, dataclass
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent.parent
# Writable data home (channels/, runtime/). Packaged builds set
# GRENSTATION_HOME=~/GrenStation; running from the repo uses the repo.
ROOT = Path(os.environ["GRENSTATION_HOME"]).expanduser() \
    if os.environ.get("GRENSTATION_HOME") else APP_ROOT

def find_asset(name: str) -> Path:
    for base in (ROOT / "assets", APP_ROOT / "assets",
                 Path("/usr/share/grenstation/seed/assets")):
        if (base / name).exists():
            return base / name
    return ROOT / "assets" / name

@dataclass
class Channel:
    number: int
    name: str
    folder: str
    kind: str = "video"  # video | guide
    logo: str = ""

    @property
    def slug(self) -> str:
        return re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")

DEFAULT_CHANNELS = [
    Channel(2, "GG Learn", "channels/02-gg-learn"),
    Channel(3, "Gren Gear Guide", "channels/03-guide", kind="guide"),
    Channel(6, "GG Toons", "channels/06-gg-toons"),
    Channel(7, "Retro Ads", "channels/07-retro-ads"),
    Channel(8, "Gren Jr", "channels/08-gren-jr"),
    Channel(9, "Grenerang", "channels/09-grenerang"),
    Channel(10, "GG Family", "channels/10-gg-family"),
    Channel(11, "Grenteen", "channels/11-grenteen"),
    Channel(23, "GG Latino", "channels/23-gg-latino"),
    Channel(32, "Disgren Channel", "channels/32-disgren"),
    Channel(40, "GG Drama", "channels/40-gg-drama"),
    Channel(41, "GG Movies", "channels/41-gg-movies"),
    Channel(42, "GG Comedy", "channels/42-gg-comedy"),
    Channel(43, "GG Edge", "channels/43-gg-edge"),
    Channel(44, "GG Classic Movies", "channels/44-gg-classic-movies"),
    Channel(48, "GG Culture", "channels/48-gg-culture"),
    Channel(49, "GG Music TV", "channels/49-gg-music-tv"),
    Channel(51, "GG Latino 2", "channels/51-gg-latino-2"),
    Channel(52, "GG Laughs", "channels/52-gg-laughs"),
    Channel(53, "GG Action", "channels/53-gg-action"),
    Channel(54, "GG Sci-Fi", "channels/54-gg-sci-fi"),
    Channel(55, "GG Feelgood", "channels/55-gg-feelgood"),
    Channel(56, "GG Stories", "channels/56-gg-stories"),
    Channel(63, "GG Weather", "channels/63-gg-weather"),
    Channel(64, "GG Money", "channels/64-gg-money"),
    Channel(70, "GG Wild", "channels/70-gg-wild"),
    Channel(71, "GG History", "channels/71-gg-history"),
    Channel(76, "GG Kitchen", "channels/76-gg-kitchen"),
    Channel(80, "GG Sports", "channels/80-gg-sports"),
]

def config_path(root: Path = ROOT) -> Path:
    return root / "channels.json"

def load_channels(root: Path = ROOT) -> list[Channel]:
    p = config_path(root)
    if not p.exists():
        return list(DEFAULT_CHANNELS)
    data = json.loads(p.read_text())
    return sorted((Channel(**c) for c in data["channels"]), key=lambda c: c.number)

def save_channels(channels: list[Channel], root: Path = ROOT) -> Path:
    p = config_path(root)
    p.write_text(json.dumps({"channels": [asdict(c) for c in channels]}, indent=2) + "\n")
    return p

def ensure_folders(channels: list[Channel], root: Path = ROOT) -> None:
    for c in channels:
        d = root / c.folder
        d.mkdir(parents=True, exist_ok=True)
        keep = d / ".gitkeep"
        if not keep.exists() and not any(d.iterdir()):
            keep.touch()
