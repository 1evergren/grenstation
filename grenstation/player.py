"""mpv playback over its JSON IPC socket."""
from __future__ import annotations
import json, socket, subprocess, time
from pathlib import Path
from .config import ROOT

class MpvPlayer:
    def __init__(self, root: Path = ROOT, fullscreen: bool = True):
        self.root = root
        self.sock_path = root / "runtime" / "mpv.sock"
        self.proc: subprocess.Popen | None = None
        self.fullscreen = fullscreen

    def start(self) -> None:
        if self.proc and self.proc.poll() is None:
            return
        (self.root / "runtime").mkdir(exist_ok=True)
        self.sock_path.unlink(missing_ok=True)
        args = ["mpv", "--idle=yes", "--force-window=yes",
                f"--input-ipc-server={self.sock_path}",
                "--loop-playlist=inf", "--image-display-duration=inf",
                "--title=GrenStation"]
        if self.fullscreen:
            args.append("--fullscreen")
        self.proc = subprocess.Popen(args, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
        for _ in range(50):
            if self.sock_path.exists():
                return
            time.sleep(0.1)
        raise RuntimeError("mpv did not start (is mpv installed?)")

    def command(self, *cmd) -> dict:
        self.start()
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(5)
            s.connect(str(self.sock_path))
            s.sendall((json.dumps({"command": list(cmd)}) + "\n").encode())
            data = b""
            while b"\n" not in data:
                chunk = s.recv(65536)
                if not chunk:
                    break
                data += chunk
        return json.loads(data.splitlines()[0]) if data else {}

    def play(self, path: str, offset: float = 0.0, rest: list[str] | None = None) -> None:
        self.command("loadfile", path, "replace", -1, f"start={offset:.1f}")
        for p in rest or []:
            self.command("loadfile", p, "append")

    def pause_toggle(self) -> None:
        self.command("cycle", "pause")

    def set_volume(self, volume: int) -> int:
        volume = max(0, min(130, int(volume)))
        self.command("set_property", "volume", volume)
        return volume

    def get_volume(self) -> float:
        return float(self.command("get_property", "volume").get("data", 100))

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            try:
                self.command("quit")
            except Exception:
                self.proc.terminate()
        self.proc = None
