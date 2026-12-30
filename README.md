# 🦊 GrenStation

**Peach-fox broadcast TV for your own files.** Original code inspired by the
idea of a home TV station: channels loop on a real schedule, so when you tune
in, the show is already playing — just like cable.

Cream + peach + gold, sharp edges, Gren Gear style. Cool and easy.

![Guide](docs/guide.png)

## Quick start

```bash
git clone <your-repo-url> grenstation
cd grenstation
./install.sh          # installs mpv, ffmpeg, Python bits (Mint/Ubuntu)
python3 -m grenstation play
```

## Add shows (drag & drop)

1. Open the `channels/` folder.
2. Drag video files into a channel folder, e.g. `channels/06-gg-toons/`.
3. Rebuild the catalog:

```bash
python3 -m grenstation rebuild
```

Empty channels show **Please Stand By** until you add files.
Use your own, public-domain, or licensed videos.

## Channels

Edit `channels.json` to rename/add channels. Default lineup includes
2 GG Learn, 3 Gren Gear Guide, 6 GG Toons, 8 Gren Jr, 32 Disgren Channel,
and 24 more placeholders.

## Remote (phone)

While playing, open on your phone (same Wi-Fi / Tailscale):

```
http://<computer-ip>:4243/
```

Channel up/down, guide, pause, volume, tap any channel.
Optional lock: `GRENSTATION_TOKEN=your-secret python3 -m grenstation play`
then open `http://<computer-ip>:4243/?token=your-secret`.

## API

| Route | What |
|---|---|
| `GET /api/status` | current channel, now/next |
| `GET /api/guide` | full guide data |
| `POST /api/tune` `{"channel": 6}` | tune |
| `POST /api/channel/up` / `down` | surf |
| `POST /api/pause` | pause/resume |
| `POST /api/volume` `{"delta": 5}` | volume |
| `POST /api/rebuild` | rescan folders |

## Commands

```bash
python3 -m grenstation init       # create folders + catalog
python3 -m grenstation rebuild    # after drag-and-drop
python3 -m grenstation play       # player + web remote
python3 -m grenstation guide      # fullscreen guide window
python3 -m grenstation guide-png  # render guide image
python3 -m grenstation status     # guide JSON
```

## How it works

- **Schedule** — each channel's files loop from midnight; tuning joins mid-show.
- **Player** — mpv over JSON IPC, playlist continues into the next show.
- **Guide** — peach-fox sharp grid rendered with Pillow, shown in mpv/Tk.
- **Remote/API** — Python stdlib HTTP server, no heavy dependencies.

## Standalone packages (.deb / AppImage)

```bash
./packaging/build-deb.sh        # dist/grenstation_0.1.0_all.deb
sudo apt install ./dist/grenstation_0.1.0_all.deb
grenstation                     # seeds ~/GrenStation, starts playing

./packaging/build-appimage.sh   # dist/GrenStation-x86_64.AppImage
chmod +x dist/GrenStation-x86_64.AppImage
./dist/GrenStation-x86_64.AppImage
```

Both seed your channels into `~/GrenStation/` on first run — drag videos
into `~/GrenStation/channels/`, then `grenstation rebuild`.
The .deb pulls in mpv/ffmpeg/Python automatically; the AppImage bundles the
app and seed but still uses system mpv, ffmpeg, python3 and Pillow
(run `./install.sh` once on Mint/Ubuntu).

## Put it on GitHub

```bash
git init && git add . && git commit -m "GrenStation 🦊"
gh repo create grenstation --public --source=. --push
# or: create an empty repo on github.com, then
git remote add origin https://github.com/<you>/grenstation.git
git push -u origin main
```

Your videos in `channels/` are git-ignored — they stay on your machine.

## License

MIT © 2026 Evergren / Gren Gear Clothing Co. See [LICENSE](LICENSE).
