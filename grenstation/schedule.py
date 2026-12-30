"""Deterministic broadcast schedule: each channel loops from local midnight,
so tuning in joins the show already in progress, like real TV."""
from __future__ import annotations
import time
from dataclasses import dataclass

@dataclass
class Slot:
    title: str
    path: str
    start: float   # epoch
    end: float
    offset: float  # seconds into the file at 'at'

def _entries(catalog: dict, number: int) -> list[dict]:
    return catalog.get(str(number), [])

def now_next(catalog: dict, number: int, at: float | None = None) -> tuple[Slot | None, Slot | None]:
    entries = _entries(catalog, number)
    if not entries:
        return None, None
    at = time.time() if at is None else at
    total = sum(e["duration"] for e in entries)
    if total <= 0:
        return None, None
    midnight = at - (at % 86400)  # UTC-day anchor; stable across restarts
    pos = (at - midnight) % total
    acc = 0.0
    for i, e in enumerate(entries):
        if acc + e["duration"] > pos:
            start = at - (pos - acc)
            cur = Slot(e["title"], e["path"], start, start + e["duration"], pos - acc)
            nxt_e = entries[(i + 1) % len(entries)]
            nxt = Slot(nxt_e["title"], nxt_e["path"], cur.end,
                       cur.end + nxt_e["duration"], 0.0)
            return cur, nxt
        acc += e["duration"]
    return None, None

def upcoming(catalog: dict, number: int, count: int = 3,
             at: float | None = None) -> list[Slot]:
    cur, _ = now_next(catalog, number, at)
    if cur is None:
        return []
    entries = _entries(catalog, number)
    idx = next(i for i, e in enumerate(entries) if e["path"] == cur.path)
    slots, start = [cur], cur.end
    for k in range(1, count):
        e = entries[(idx + k) % len(entries)]
        slots.append(Slot(e["title"], e["path"], start, start + e["duration"], 0.0))
        start += e["duration"]
    return slots
