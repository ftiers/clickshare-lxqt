<div align="right">
  🌐 <a href="README.md">🇫🇷 FR</a> | <a href="README.en.md">🇬🇧 EN</a> | <a href="README.es.md">🇪🇸 ES</a> | <a href="README.de.md">🇩🇪 DE</a> | <b>🇮🇹 IT</b> | <a href="README.nl.md">🇳🇱 NL</a> | <a href="README.pt.md">🇵🇹 PT</a>
</div>

# ClickShare LXQt

[![Release](https://img.shields.io/github/v/release/ftiers/clickshare-lxqt)](https://github.com/ftiers/clickshare-lxqt/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20%7C%20LXQt%20%7C%20Wayland-informational)](https://github.com/ftiers/clickshare-lxqt)
[![Lingue: 7](https://img.shields.io/badge/Lingue-FR%20%7C%20EN%20%7C%20ES%20%7C%20DE%20%7C%20IT%20%7C%20NL%20%7C%20PT-green.svg)](#lingue--internazionalizzazione)

Applicazione desktop nativa **LXQt (PyQt6)** per rilevare e proiettare il tuo schermo Linux (Wayland / `labwc` o X11) su un'unità base **Barco ClickShare** (serie **C, CX, CB, CSE, CS**).

![Screenshot di ClickShare LXQt](docs/screenshot.png)

---

## Requisiti

| Pacchetto / Strumento | Scopo | Obbligatorio? |
|---|---|---|
| `python3` + `python3-pyqt6` | Interfaccia grafica nativa LXQt | **Sì** |
| `avahi-utils` (`avahi-browse`) | Rilevamento automatico mDNS sulla rete locale | Consigliato |
| `google-chrome` (o `chromium`) | Trasmissione **Google Cast** (metodo ufficiale Barco su Linux) | Consigliato |
| `gnome-network-displays` | Trasmissione **Miracast (Wi-Fi Direct)** | Opzionale |
| `network-manager` (`nmcli`) | Scansione e connessione alle reti Wi-Fi `ClickShare-*` | Opzionale |
| `usbutils` (`lsusb`) | Rilevamento di un pulsante USB Barco ClickShare collegato | Opzionale |
| `wl-mirror` (`wl-present`) | Duplicazione rapida dello schermo su Wayland / `labwc` | Opzionale |

Installazione rapida su **Debian / Ubuntu**:
```bash
sudo apt-get install -y python3-pyqt6 avahi-utils network-manager usbutils gnome-network-displays wl-mirror
```

---

## Installazione

```bash
git clone https://github.com/ftiers/clickshare-lxqt.git
cd clickshare-lxqt
./install.sh
```

Lo script `install.sh` installa:
- l'icona vettoriale in `~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg`
- il lanciatore nel menu **Applicazioni** (`~/.local/share/applications/clickshare-lxqt.desktop`)

Esecuzione senza installazione:
```bash
python3 run.py
```

### Disinstallazione
```bash
rm -f ~/.local/share/applications/clickshare-lxqt.desktop \
      ~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg
```

---

## Utilizzo

1. Avvia **ClickShare LXQt** dal menu **Applicazioni** (o con `python3 run.py`).
2. **Rilevamento automatico** all'avvio (e tramite **Aggiorna** / `F5`):
   - servizi **mDNS / Avahi** (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`),
   - reti **Wi-Fi `ClickShare-*`** vicine (`nmcli`),
   - **Pulsante USB ClickShare** (`lsusb`, Barco VID `0600`).
3. **Se non compare alcun dispositivo** (rete aziendale che blocca mDNS): inserisci l'IP mostrato sullo schermo della sala in **IP manuale** e fai clic su **Usa questo IP**.
4. **Scegli una modalità di proiezione**:
   - **Trasmetti via Google Cast (Chrome)** *(consigliato)*: apre Google Chrome; fai clic su **⋮ → Trasmetti, salva e condividi → Trasmetti…**, scegli **Sorgente: Trasmetti schermo** e seleziona l'unità ClickShare.
   - **Trasmetti via Miracast (Wi-Fi Direct)**: avvia `gnome-network-displays`; seleziona lo schermo wireless della sala.
   - **Apri interfaccia Web del dispositivo**: apre `http://<ip>` nel browser predefinito.
   - **Connetti al Wi-Fi ClickShare**: si connette via `nmcli` all'access point `ClickShare-*` selezionato.
   - **Mirror Wayland (`wl-present`)**: duplica uno schermo o un'area su un monitor/proiettore secondario sotto `labwc` / wlroots.
5. **Aiuto → Manuale utente** (`F1`) e **Aiuto → Informazioni** mostrano la guida, la versione, il commit/build Git, lo sviluppatore e le informazioni di sistema.

---

## Lingue / Internazionalizzazione

Dalla **v1.2.0**, ClickShare LXQt supporta **7 lingue**: `fr`, `en`, `es`, `de`, `it`, `nl`, `pt`.

- **Predefinita**: rileva automaticamente la lingua del sistema operativo (`LC_ALL`, `LC_MESSAGES`, `LANG`, `LANGUAGE`, `locale`, `QLocale`), con fallback su **inglese (`en`)** se la lingua non è ancora tradotta.
- **Cambio manuale**: usa il menu **Lingua** per cambiare lingua all'istante senza riavviare (preferenza salvata in `~/.config/clickshare-lxqt/config.json`).

---

## Compatibilità per modello

| Serie ClickShare | Google Cast (Chrome) | Miracast (Wi-Fi Direct) | Wi-Fi / Web |
|---|---|---|---|
| **C-5 / C-10** | ✅ Sì | ✅ Sì | ✅ Sì |
| **CX-20 / CX-30 / CX-50** | ✅ Sì | ✅ Sì | ✅ Sì |
| **CB Core / CB Pro** | ✅ Sì | ✅ Sì | ✅ Sì |
| **CSE-200 / CSE-800** | ⚠️ Secondo firmware | ⚠️ Secondo config. | ✅ Sì |
| **CS-100** | ❌ No | ❌ No | ✅ Solo rilevamento / Web |

---

## Limitazioni note

- **Protocollo proprietario chiuso**: Barco non pubblica specifiche aperte né un client Linux moderno. Il protocollo nativo ClickShare (e l'abbinamento crittografico del pulsante USB) è proprietario e crittografato.
- **Pulsante USB ClickShare**: la sua presenza viene rilevata (`lsusb`, Barco VID `0600`), ma l'eseguibile Windows/macOS integrato non funziona nativamente su Linux.
- **Reti aziendali (mDNS bloccato)**: in caso di isolamento client o blocco multicast mDNS, utilizza **IP manuale** o **Miracast (Wi-Fi Direct)**.
- **Configurazione unità base**: Google Cast e Miracast devono essere abilitati dall'amministratore IT.

---

## Risoluzione dei problemi

- **Nessun dispositivo mDNS trovato**: verifica che Avahi sia in esecuzione:
  ```bash
  systemctl status avahi-daemon
  avahi-browse -rt _googlecast._tcp
  ```
- **Miracast non rileva nulla**: assicurati che il Wi-Fi sia attivo e avvia `gnome-network-displays` da terminale per leggere eventuali errori.
- **L'interfaccia Web rifiuta HTTP**: prova `https://<ip>` nel browser (certificati autofirmati comuni sulle unità ClickShare).

---

## Licenza

Rilasciato sotto [Licenza MIT](LICENSE).
