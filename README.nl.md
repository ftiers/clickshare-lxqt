<div align="right">
  🌐 <a href="README.md">🇫🇷 FR</a> | <a href="README.en.md">🇬🇧 EN</a> | <a href="README.es.md">🇪🇸 ES</a> | <a href="README.de.md">🇩🇪 DE</a> | <a href="README.it.md">🇮🇹 IT</a> | <b>🇳🇱 NL</b> | <a href="README.pt.md">🇵🇹 PT</a>
</div>

# ClickShare LXQt

[![Release](https://img.shields.io/github/v/release/ftiers/clickshare-lxqt)](https://github.com/ftiers/clickshare-lxqt/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20%7C%20LXQt%20%7C%20Wayland-informational)](https://github.com/ftiers/clickshare-lxqt)
[![Talen: 7](https://img.shields.io/badge/Talen-FR%20%7C%20EN%20%7C%20ES%20%7C%20DE%20%7C%20IT%20%7C%20NL%20%7C%20PT-green.svg)](#talen--internationalisatie)

Native **LXQt (PyQt6)** desktop-app om je Linux-scherm (Wayland / `labwc` of X11) te detecteren en draadloos te delen naar een **Barco ClickShare**-basisstation (series **C, CX, CB, CSE, CS**).

![Screenshot van ClickShare LXQt](docs/screenshot.png)

---

## Vereisten

| Pakket / Hulpmiddel | Doel | Vereist? |
|---|---|---|
| `python3` + `python3-pyqt6` | Native grafische LXQt-interface | **Ja** |
| `avahi-utils` (`avahi-browse`) | Automatische mDNS-detectie op het lokale netwerk | Aanbevolen |
| `google-chrome` (of `chromium`) | **Google Cast**-streaming (officiële Barco-methode op Linux) | Aanbevolen |
| `gnome-network-displays` | **Miracast (Wi-Fi Direct)**-streaming | Optioneel |
| `network-manager` (`nmcli`) | Scannen en verbinden met `ClickShare-*` Wi-Fi-netwerken | Optioneel |
| `usbutils` (`lsusb`) | Detectie van een aangesloten Barco ClickShare USB-knop | Optioneel |
| `wl-mirror` (`wl-present`) | Snelle schermspiegeling onder Wayland / `labwc` | Optioneel |

Snelle installatie op **Debian / Ubuntu**:
```bash
sudo apt-get install -y python3-pyqt6 avahi-utils network-manager usbutils gnome-network-displays wl-mirror
```

---

## Installatie

```bash
git clone https://github.com/ftiers/clickshare-lxqt.git
cd clickshare-lxqt
./install.sh
```

`install.sh` installeert:
- het vectorpictogram in `~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg`
- de snelkoppeling in het menu **Toepassingen** (`~/.local/share/applications/clickshare-lxqt.desktop`)

Uitvoeren zonder installatie:
```bash
python3 run.py
```

### Verwijderen
```bash
rm -f ~/.local/share/applications/clickshare-lxqt.desktop \
      ~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg
```

---

## Gebruik

1. Start **ClickShare LXQt** vanuit het menu **Toepassingen** (of via `python3 run.py`).
2. **Automatische detectie** bij het opstarten (en via **Vernieuwen** / `F5`):
   - **mDNS / Avahi**-services (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`),
   - nabijgelegen **`ClickShare-*` Wi-Fi-netwerken** (`nmcli`),
   - **ClickShare USB-knop** (`lsusb`, Barco VID `0600`).
3. **Als er geen apparaat verschijnt** (bedrijfsnetwerk blokkeert mDNS): voer het IP-adres op het kamerscherm in bij **Handmatig IP** en klik op **Dit IP gebruiken**.
4. **Kies een projectiemodus**:
   - **Casten via Google Cast (Chrome)** *(aanbevolen)*: opent Google Chrome; klik op **⋮ → Casten, opslaan en delen → Casten…**, kies **Bron: Scherm casten** en selecteer ClickShare.
   - **Casten via Miracast (Wi-Fi Direct)**: start `gnome-network-displays`; kies het draadloze scherm.
   - **Webinterface van apparaat openen**: opent `http://<ip>` in je standaardbrowser.
   - **Verbinden met ClickShare Wi-Fi**: verbindt via `nmcli` met het geselecteerde `ClickShare-*`-toegangspunt.
   - **Wayland-spiegeling (`wl-present`)**: spiegelt een scherm of gebied onder `labwc` / wlroots.
5. **Help → Handleiding** (`F1`) en **Help → Over** tonen de handleiding, versie, Git-commit/build, ontwikkelaar en systeeminformatie.

---

## Talen / Internationalisatie

Vanaf **v1.2.0** ondersteunt ClickShare LXQt **7 talen**: `fr`, `en`, `es`, `de`, `it`, `nl`, `pt`.

- **Standaard**: detecteert automatisch de taal van je besturingssysteem (`LC_ALL`, `LC_MESSAGES`, `LANG`, `LANGUAGE`, `locale`, `QLocale`), met fallback naar **Engels (`en`)**.
- **Handmatig wisselen**: gebruik het menu **Taal** om direct te wisselen zonder opnieuw op te starten (voorkeur opgeslagen in `~/.config/clickshare-lxqt/config.json`).

---

## Modelcompatibiliteit

| ClickShare-serie | Google Cast (Chrome) | Miracast (Wi-Fi Direct) | Wi-Fi / Web |
|---|---|---|---|
| **C-5 / C-10** | ✅ Ja | ✅ Ja | ✅ Ja |
| **CX-20 / CX-30 / CX-50** | ✅ Ja | ✅ Ja | ✅ Ja |
| **CB Core / CB Pro** | ✅ Ja | ✅ Ja | ✅ Ja |
| **CSE-200 / CSE-800** | ⚠️ Afh. van firmware | ⚠️ Afh. van config. | ✅ Ja |
| **CS-100** | ❌ Nee | ❌ Nee | ✅ Alleen detectie / Web |

---

## Bekende beperkingen

- **Gesloten eigen protocol**: Barco publiceert geen open specificatie of moderne Linux-client. Het native ClickShare-protocol (en de USB-knopkoppeling) is gesloten en versleuteld.
- **ClickShare USB-knop**: de aanwezigheid wordt gedetecteerd (`lsusb`, Barco VID `0600`), maar het meegeleverde Windows/macOS-programma werkt niet native op Linux.
- **Bedrijfsnetwerken (mDNS geblokkeerd)**: gebruik **Handmatig IP** of **Miracast (Wi-Fi Direct)** als multicast mDNS wordt geblokkeerd.
- **Basisstation-instellingen**: Google Cast en Miracast moeten door de IT-beheerder worden ingeschakeld.

---

## Probleemoplossing

- **Geen mDNS-apparaten gevonden**: controleer of Avahi actief is:
  ```bash
  systemctl status avahi-daemon
  avahi-browse -rt _googlecast._tcp
  ```
- **Miracast vindt niets**: controleer of Wi-Fi aan staat en start `gnome-network-displays` vanuit een terminal.
- **Webinterface weigert HTTP**: probeer `https://<ip>` in de browser (zelfondertekende certificaten komen vaak voor).

---

## Licentie

Uitgebracht onder de [MIT-licentie](LICENSE).
