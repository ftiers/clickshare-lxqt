<div align="right">
  🌐 <a href="README.md">🇫🇷 FR</a> | <a href="README.en.md">🇬🇧 EN</a> | <a href="README.es.md">🇪🇸 ES</a> | <b>🇩🇪 DE</b> | <a href="README.it.md">🇮🇹 IT</a> | <a href="README.nl.md">🇳🇱 NL</a> | <a href="README.pt.md">🇵🇹 PT</a>
</div>

# ClickShare LXQt

[![Release](https://img.shields.io/github/v/release/ftiers/clickshare-lxqt)](https://github.com/ftiers/clickshare-lxqt/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20%7C%20LXQt%20%7C%20Wayland-informational)](https://github.com/ftiers/clickshare-lxqt)
[![Sprachen: 7](https://img.shields.io/badge/Sprachen-FR%20%7C%20EN%20%7C%20ES%20%7C%20DE%20%7C%20IT%20%7C%20NL%20%7C%20PT-green.svg)](#sprachen--internationalisierung)

Native **LXQt (PyQt6)** Desktop-Anwendung zum Erkennen und Übertragen Ihres Linux-Bildschirms (Wayland / `labwc` oder X11) auf eine **Barco ClickShare**-Basiseinheit (Serien **C, CX, CB, CSE, CS**).

![Screenshot von ClickShare LXQt](docs/screenshot.png)

---

## Voraussetzungen

| Paket / Werkzeug | Zweck | Erforderlich? |
|---|---|---|
| `python3` + `python3-pyqt6` | Native grafische LXQt-Oberfläche | **Ja** |
| `avahi-utils` (`avahi-browse`) | Automatische mDNS-Erkennung im lokalen Netzwerk | Empfohlen |
| `google-chrome` (oder `chromium`) | **Google Cast**-Übertragung (offizielle Barco-Methode unter Linux) | Empfohlen |
| `gnome-network-displays` | **Miracast (Wi-Fi Direct)**-Übertragung | Optional |
| `network-manager` (`nmcli`) | Suche und Verbindung zu `ClickShare-*`-WLAN-Netzwerken | Optional |
| `usbutils` (`lsusb`) | Erkennung eines angeschlossenen Barco ClickShare-USB-Buttons | Optional |
| `wl-mirror` (`wl-present`) | Schnelle Bildschirmspiegelung unter Wayland / `labwc` | Optional |

Schnellinstallation unter **Debian / Ubuntu**:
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

`install.sh` installiert:
- das Vektorsymbol nach `~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg`
- den Starter im **Anwendungsmenü** (`~/.local/share/applications/clickshare-lxqt.desktop`)

Starten ohne Installation:
```bash
python3 run.py
```

### Deinstallation
```bash
rm -f ~/.local/share/applications/clickshare-lxqt.desktop \
      ~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg
```

---

## Nutzung

1. Starte **ClickShare LXQt** aus dem **Anwendungsmenü** (oder mit `python3 run.py`).
2. **Automatische Erkennung** beim Start (und über **Aktualisieren** / `F5`):
   - **mDNS / Avahi**-Dienste (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`),
   - nahegelegene **`ClickShare-*`-WLANs** (`nmcli`),
   - **ClickShare-USB-Button** (`lsusb`, Barco VID `0600`).
3. **Wenn kein Gerät erscheint** (z. B. Firmennetz blockiert mDNS): Gib die auf dem Raumbildschirm angezeigte IP unter **Manuelle IP** ein und klicke auf **Diese IP nutzen**.
4. **Projektionsmodus wählen**:
   - **Über Google Cast (Chrome) teilen** *(empfohlen)*: öffnet Google Chrome; klicke auf **⋮ → Streamen, speichern und teilen → Streamen…**, wähle **Quelle: Bildschirm streamen** und dann das ClickShare-Gerät.
   - **Über Miracast (Wi-Fi Direct) teilen**: startet `gnome-network-displays`; wähle das kabellose Display des Raums aus.
   - **Weboberfläche des Geräts öffnen**: öffnet `http://<ip>` im Standardbrowser.
   - **Mit ClickShare-WLAN verbinden**: verbindet sich über `nmcli` mit dem gewählten `ClickShare-*`-Zugangspunkt.
   - **Wayland-Spiegelung (`wl-present`)**: spiegelt einen Bildschirm oder Bereich unter `labwc` / wlroots.
5. **Hilfe → Benutzerhandbuch** (`F1`) und **Hilfe → Über** zeigen Anleitung, Version, Git-Commit/Build, Entwickler und Systeminfos.

---

## Sprachen / Internationalisierung

Ab **v1.2.0** unterstützt ClickShare LXQt **7 Sprachen**: `fr`, `en`, `es`, `de`, `it`, `nl`, `pt`.

- **Standard**: erkennt automatisch die Betriebssystemsprache (`LC_ALL`, `LC_MESSAGES`, `LANG`, `LANGUAGE`, `locale`, `QLocale`); Fallback auf **Englisch (`en`)**, falls die Sprache nicht unterstützt wird.
- **Manueller Wechsel**: Über das Menü **Sprache** lässt sich die Sprache sofort ohne Neustart wechseln (gespeichert in `~/.config/clickshare-lxqt/config.json`).

---

## Modellkompatibilität

| ClickShare-Serie | Google Cast (Chrome) | Miracast (Wi-Fi Direct) | WLAN / Web |
|---|---|---|---|
| **C-5 / C-10** | ✅ Ja | ✅ Ja | ✅ Ja |
| **CX-20 / CX-30 / CX-50** | ✅ Ja | ✅ Ja | ✅ Ja |
| **CB Core / CB Pro** | ✅ Ja | ✅ Ja | ✅ Ja |
| **CSE-200 / CSE-800** | ⚠️ Je nach Firmware | ⚠️ Je nach Konfig. | ✅ Ja |
| **CS-100** | ❌ Nein | ❌ Nein | ✅ Nur Erkennung / Web |

---

## Bekannte Einschränkungen

- **Proprietäres geschlossenes Protokoll**: Barco veröffentlicht weder eine offene Spezifikation noch einen modernen Linux-Client. Das native ClickShare-Protokoll (und die USB-Button-Kopplung) ist proprietär und verschlüsselt.
- **ClickShare-USB-Button**: Die Anwesenheit wird erkannt (`lsusb`, Barco VID `0600`), die eingebettete Windows/macOS-Datei läuft jedoch nicht nativ unter Linux.
- **Firmennetze (mDNS blockiert)**: Bei Client-Isolation oder blockiertem mDNS-Multicast bitte **Manuelle IP** oder **Miracast (Wi-Fi Direct)** verwenden.
- **Basiseinheitskonfiguration**: Google Cast und Miracast müssen vom IT-Administrator aktiviert sein.

---

## Fehlerbehebung

- **Keine mDNS-Geräte gefunden**: Prüfe, ob Avahi läuft:
  ```bash
  systemctl status avahi-daemon
  avahi-browse -rt _googlecast._tcp
  ```
- **Miracast findet nichts**: Prüfe, ob WLAN aktiviert ist, und starte `gnome-network-displays` im Terminal für Fehlermeldungen.
- **Weboberfläche verweigert HTTP**: Versuche `https://<ip>` im Browser (häufig selbstsignierte Zertifikate).

---

## Lizenz

Veröffentlicht unter der [MIT-Lizenz](LICENSE).
