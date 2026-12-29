# ClickShare LXQt

[![Release](https://img.shields.io/github/v/release/ftiers/clickshare-lxqt)](https://github.com/ftiers/clickshare-lxqt/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20%7C%20LXQt%20%7C%20Wayland-informational)](https://github.com/ftiers/clickshare-lxqt)

**[Français](README.md)** | **English**

Native **LXQt (PyQt6)** desktop application to discover and cast your Linux screen (Wayland / `labwc` or X11) to a **Barco ClickShare** base unit (**C, CX, CB, CSE, CS** series).

![ClickShare LXQt Screenshot](docs/screenshot.png)

---

## Requirements

| Package / Tool | Purpose | Required? |
|---|---|---|
| `python3` + `python3-pyqt6` | Native LXQt graphical interface | **Yes** |
| `avahi-utils` (`avahi-browse`) | Automatic mDNS discovery on local network | Recommended |
| `google-chrome` (or `chromium`) | **Google Cast** streaming (Barco's recommended method on Linux) | Recommended |
| `gnome-network-displays` | **Miracast (Wi-Fi Direct)** streaming | Optional |
| `network-manager` (`nmcli`) | Scan & connect to `ClickShare-*` Wi-Fi APs | Optional |
| `usbutils` (`lsusb`) | Detect plugged-in Barco ClickShare USB button | Optional |
| `wl-mirror` (`wl-present`) | Quick screen mirroring on Wayland / `labwc` | Optional |

Quick install on **Debian / Ubuntu**:
```bash
sudo apt-get install -y python3-pyqt6 avahi-utils network-manager usbutils gnome-network-displays wl-mirror
```

---

## Installation

```bash
git clone https://github.com/ftiers/clickshare-lxqt.git
cd clickshare-lxqt
./install.sh
```

`install.sh` installs:
- the vector icon into `~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg`
- the launcher into your Applications menu (`~/.local/share/applications/clickshare-lxqt.desktop`)

Run without installing:
```bash
python3 run.py
```

---

## Usage

1. Launch **ClickShare LXQt** from the Applications menu (or `python3 run.py`).
2. **Automatic discovery** runs on startup (and via **Refresh** / `F5`):
   - **mDNS / Avahi** (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`),
   - nearby **`ClickShare-*` Wi-Fi APs** (`nmcli`),
   - **ClickShare USB Button** (`lsusb`, Barco VID `0600`).
3. If mDNS is blocked on a corporate VLAN, enter the room IP in **IP manuelle** and click **Utiliser cette IP**.
4. Choose a projection mode:
   - **Google Cast (Chrome)** *(recommended)*: cast your screen from Chrome's Cast menu.
   - **Miracast (Wi-Fi Direct)**: launches `gnome-network-displays`.
   - **Web interface**: opens `http://<ip>` in your default browser.
   - **ClickShare Wi-Fi**: connects to the selected `ClickShare-*` AP via `nmcli`.
   - **Wayland Mirror (`wl-present`)**: mirrors an output or region on `labwc` / wlroots.
5. Built-in **Help → User Manual** (`F1`) and **Help → About** dialogs display the guide, version, Git commit/build, developer, and environment info.

---

## Model Compatibility

| ClickShare Series | Google Cast (Chrome) | Miracast (Wi-Fi Direct) | Wi-Fi / Web |
|---|---|---|---|
| **C-5 / C-10** | ✅ Yes | ✅ Yes | ✅ Yes |
| **CX-20 / CX-30 / CX-50** | ✅ Yes | ✅ Yes | ✅ Yes |
| **CB Core / CB Pro** | ✅ Yes | ✅ Yes | ✅ Yes |
| **CSE-200 / CSE-800** | ⚠️ Firmware-dependent | ⚠️ Config-dependent | ✅ Yes |
| **CS-100** | ❌ No | ❌ No | ✅ Discovery / Web only |

---

## Known Limitations

- Barco's native ClickShare protocol and USB Button cryptographic pairing are **proprietary and encrypted**; this application does not reimplement them.
- The ClickShare USB Button is detected via `lsusb`, but its embedded Windows/macOS executable does not run natively on Linux.
- Google Cast and Miracast must be enabled on the base unit by the IT administrator.

---

## License

Released under the [MIT License](LICENSE).
