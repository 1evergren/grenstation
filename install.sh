#!/usr/bin/env bash
# GrenStation one-click install (Debian/Ubuntu/Linux Mint)
set -e
cd "$(dirname "$0")"
echo "🦊 Installing GrenStation…"
sudo apt-get update
sudo apt-get install -y mpv ffmpeg python3 python3-pip python3-tk python3-pil
python3 -m grenstation init
cat > ~/.local/share/applications/grenstation.desktop <<EOF
[Desktop Entry]
Type=Application
Name=GrenStation
Comment=Peach fox TV
Exec=python3 -m grenstation play
Path=$PWD
Icon=$PWD/assets/fox.png
Terminal=false
Categories=AudioVideo;TV;
EOF
echo "✅ Done. Drag videos into channels/ folders, then run:"
echo "   python3 -m grenstation rebuild"
echo "   python3 -m grenstation play"
echo "Remote on your phone: http://<this-computer-ip>:4243/"
