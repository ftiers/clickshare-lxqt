#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ICON_DIR="${HOME}/.local/share/icons/hicolor/scalable/apps"
APP_DIR="${HOME}/.local/share/applications"

mkdir -p "$ICON_DIR" "$APP_DIR"

cp "$REPO_DIR/clickshare-lxqt.svg" "$ICON_DIR/clickshare-lxqt.svg"

cat > "$APP_DIR/clickshare-lxqt.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=ClickShare LXQt
Comment=Projeter votre écran Linux sur un Barco ClickShare (Google Cast, Miracast, Wi-Fi)
Exec=python3 ${REPO_DIR}/run.py
Icon=clickshare-lxqt
StartupWMClass=clickshare-lxqt
Terminal=false
Categories=Network;AudioVideo;Utility;
Keywords=clickshare;barco;cast;miracast;projection;screen;
EOF

chmod +x "$APP_DIR/clickshare-lxqt.desktop"

if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "${HOME}/.local/share/icons/hicolor" >/dev/null 2>&1 || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APP_DIR" >/dev/null 2>&1 || true
fi

echo "ClickShare LXQt installé dans le menu Applications."
