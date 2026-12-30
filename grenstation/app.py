"""GrenStation controller: tune channels, join shows in progress."""
from __future__ import annotations
import json, time
from pathlib import Path
from . import catalog as catalog_mod
from .config import ROOT, ensure_folders, find_asset, load_channels
from .guide import save_guide
from .player import MpvPlayer
from .schedule import now_next

class GrenStation:
    def __init__(self, root: Path = ROOT, player: MpvPlayer | None = None):
        self.root = root
        self.channels = load_channels(root)
        self.catalog = catalog_mod.load_catalog(root)
        self.player = player or MpvPlayer(root)
        self.current = 3
        self.volume = 70
        self.paused = False

    def init(self) -> None:
        ensure_folders(self.channels, self.root)
        self.rebuild()

    def rebuild(self) -> dict:
        self.catalog = catalog_mod.rebuild(self.channels, self.root)
        return self.catalog

    def channel(self, number: int):
        return next((c for c in self.channels if c.number == number), None)

    def tune(self, number: int) -> dict:
        ch = self.channel(number)
        if ch is None:
            raise ValueError(f"No channel {number}")
        self.current = number
        if ch.kind == "guide":
            img = save_guide(self.channels, self.catalog, selected=number, root=self.root)
            self.player.play(str(img))
            title = "Peach Fox Guide"
        else:
            cur, _ = now_next(self.catalog, number)
            if cur is None:
                standby = find_asset("standby.mp4")
                self.player.play(str(standby))
                title = "Please Stand By"
            else:
                entries = self.catalog.get(str(number), [])
                idx = next(i for i, e in enumerate(entries) if e["path"] == cur.path)
                rest = [e["path"] for e in entries[idx + 1:] + entries[:idx]]
                self.player.play(cur.path, offset=cur.offset, rest=rest)
                title = cur.title
        self._save_state(title)
        return self.status()

    def step(self, delta: int) -> dict:
        nums = [c.number for c in self.channels]
        i = nums.index(self.current) if self.current in nums else 0
        return self.tune(nums[(i + delta) % len(nums)])

    def status(self) -> dict:
        ch = self.channel(self.current)
        cur, nxt = now_next(self.catalog, self.current)
        return {
            "channel": self.current,
            "name": ch.name if ch else "",
            "now": cur.title if cur else ("Peach Fox Guide" if ch and ch.kind == "guide"
                                          else "Please Stand By"),
            "next": nxt.title if nxt else None,
            "volume": self.volume, "paused": self.paused,
            "time": time.time(),
        }

    def guide_data(self) -> list[dict]:
        out = []
        for c in self.channels:
            cur, nxt = now_next(self.catalog, c.number)
            out.append({"number": c.number, "name": c.name, "kind": c.kind,
                        "now": cur.title if cur else "Please Stand By",
                        "next": nxt.title if nxt else None,
                        "videos": len(self.catalog.get(str(c.number), []))})
        return out

    def _save_state(self, title: str) -> None:
        (self.root / "runtime").mkdir(exist_ok=True)
        (self.root / "runtime" / "state.json").write_text(json.dumps(
            {"channel": self.current, "title": title, "time": time.time()}, indent=2))
