<div align="right">
  🌐 <a href="README.md">🇫🇷 FR</a> | <b>🇬🇧 EN</b> | <a href="README.es.md">🇪🇸 ES</a> | <a href="README.de.md">🇩🇪 DE</a> | <a href="README.it.md">🇮🇹 IT</a> | <a href="README.nl.md">🇳🇱 NL</a> | <a href="README.pt.md">🇵🇹 PT</a>
</div>

# ClickShare LXQt

[![Release](https://img.shields.io/github/v/release/ftiers/clickshare-lxqt)](https://github.com/ftiers/clickshare-lxqt/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20%7C%20LXQt%20%7C%20Wayland-informational)](https://github.com/ftiers/clickshare-lxqt)
[![Languages: 7](https://img.shields.io/badge/Languages-FR%20%7C%20EN%20%7C%20ES%20%7C%20DE%20%7C%20IT%20%7C%20NL%20%7C%20PT-green.svg)](#languages--internationalization)

Native **LXQt (PyQt6)** desktop application to discover and cast your Linux screen (Wayland / `labwc` or X11) to a **Barco ClickShare** base unit (**C, CX, CB, CSE, CS** series).

![ClickShare LXQt Screenshot](docs/screenshot.png)

---

## Requirements

| Package / Tool | Purpose | Required? |
|---|---|---|
| `python3` + `python3-pyqt6` | Native LXQt graphical interface | **Yes** |
| `avahi-utils` (`avahi-browse`) | Automatic mDNS discovery on the local network | Recommended |
| `google-chrome` (or `chromium`) | **Google Cast** streaming (Barco's recommended method on Linux) | Recommended |
| `gnome-network-displays` | **Miracast (Wi-Fi Direct)** streaming | Optional |
| `network-manager` (`nmcli`) | Scan & connect to `ClickShare-*` Wi-Fi access points | Optional |
| `usbutils` (`lsusb`) | Detect a plugged-in Barco ClickShare USB button | Optional |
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

### Uninstallation
```bash
rm -f ~/.local/share/applications/clickshare-lxqt.desktop \
      ~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg
```

---

## Usage

1. Launch **ClickShare LXQt** from the Applications menu (or `python3 run.py`).
2. **Automatic discovery** runs on startup (and via **Refresh** / `F5`):
   - **mDNS / Avahi** (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`),
   - nearby **`ClickShare-*` Wi-Fi networks** (`nmcli`),
   - **ClickShare USB Button** (`lsusb`, Barco VID `0600`).
3. **If no device appears** (for example, on a corporate VLAN blocking mDNS multicast): enter the IP address shown on the room display in **Manual IP** and click **Use this IP**.
4. **Choose a projection mode**:
   - **Cast via Google Cast (Chrome)** *(recommended)*: opens Google Chrome; click **⋮ → Cast, save, and share → Cast…**, select **Source: Cast screen**, then choose the ClickShare unit.
   - **Cast via Miracast (Wi-Fi Direct)**: launches `gnome-network-displays`; select the room wireless display from the list.
   - **Open Base Unit Web Interface**: opens `http://<ip>` in your default browser.
   - **Connect to ClickShare Wi-Fi**: connects via `nmcli` to the selected `ClickShare-*` access point.
   - **Wayland Mirror (`wl-present`)**: mirrors an output or region to a secondary monitor/projector on `labwc` / wlroots.
5. Built-in **Help → User Manual** (`F1`) and **Help → About** dialogs display the guide, version, Git commit/build, developer, and environment info.

---

## Languages / Internationalization

Starting with **v1.2.0**, ClickShare LXQt supports **7 languages**:

- Français (`fr`)
- English (`en`)
- Español (`es`)
- Deutsch (`de`)
- Italiano (`it`)
- Nederlands (`nl`)
- Português (`pt`)

- **Default**: automatically detects your operating system language (`LC_ALL`, `LC_MESSAGES`, `LANG`, `LANGUAGE`, `locale`, `QLocale`), falling back to **English (`en`)** if the OS language is not yet translated.
- **Manual switching**: open the **Language** menu to switch languages live without restarting the application. Your preference (`"auto"` or a language code) is saved in `~/.config/clickshare-lxqt/config.json`.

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

- **Proprietary closed protocol**: Barco does not publish an open specification or a modern Linux client. The native ClickShare protocol (and USB Button cryptographic pairing) is proprietary and encrypted; this application does not reimplement it.
- **ClickShare USB Button**: its presence is detected (`lsusb`, Barco Vendor ID `0600`), but the Windows/macOS executable embedded on the button does not run natively on Linux.
- **Corporate networks (blocked mDNS)**: automatic discovery may return nothing if the room Wi-Fi isolates clients or blocks mDNS multicast. Use **Manual IP** or **Miracast (Wi-Fi Direct)** instead.
- **Base unit configuration**: Google Cast and Miracast must be enabled on the ClickShare base unit by the IT administrator.

---

## Troubleshooting

- **No mDNS devices found**: verify that Avahi is running:
  ```bash
  systemctl status avahi-daemon
  avahi-browse -rt _googlecast._tcp
  ```
- **Miracast finds nothing**: make sure Wi-Fi is enabled and run `gnome-network-displays` from a terminal to inspect any error messages.
- **Web interface refuses HTTP**: try `https://<ip>` in your browser (self-signed certificates are common on ClickShare base units).

---

## License

Released under the [MIT License](LICENSE).
