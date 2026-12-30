"""Command line: grenstation init|rebuild|play|guide|serve|status"""
from __future__ import annotations
import argparse, json
from .app import GrenStation
from .api import serve
from .config import save_channels
from .guide import save_guide, show_guide

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="grenstation", description="GrenStation — peach fox TV")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create channel folders + catalog")
    sub.add_parser("rebuild", help="rescan channel folders after drag-and-drop")
    play = sub.add_parser("play", help="start player + remote")
    play.add_argument("--channel", type=int, default=3)
    play.add_argument("--port", type=int, default=4243)
    sub.add_parser("guide", help="open fullscreen guide window")
    sub.add_parser("guide-png", help="render guide to runtime/guide.png")
    sub.add_parser("status", help="print guide data as JSON")
    args = p.parse_args(argv)
    station = GrenStation()
    if args.cmd == "init":
        save_channels(station.channels)
        station.init()
        print("Folders ready. Drag videos into channels/<number>-<name>/ then: grenstation rebuild")
    elif args.cmd == "rebuild":
        cat = station.rebuild()
        print(json.dumps({k: len(v) for k, v in cat.items()}, indent=2))
    elif args.cmd == "play":
        station.init(); station.tune(args.channel)
        serve(station, port=args.port)
    elif args.cmd == "guide":
        station.init()
        show_guide(station.channels, station.catalog, on_tune=station.tune)
    elif args.cmd == "guide-png":
        station.init()
        print(save_guide(station.channels, station.catalog))
    elif args.cmd == "status":
        station.init()
        print(json.dumps(station.guide_data(), indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
