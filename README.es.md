<div align="right">
  🌐 <a href="README.md">🇫🇷 FR</a> | <a href="README.en.md">🇬🇧 EN</a> | <b>🇪🇸 ES</b> | <a href="README.de.md">🇩🇪 DE</a> | <a href="README.it.md">🇮🇹 IT</a> | <a href="README.nl.md">🇳🇱 NL</a> | <a href="README.pt.md">🇵🇹 PT</a>
</div>

# ClickShare LXQt

[![Release](https://img.shields.io/github/v/release/ftiers/clickshare-lxqt)](https://github.com/ftiers/clickshare-lxqt/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20%7C%20LXQt%20%7C%20Wayland-informational)](https://github.com/ftiers/clickshare-lxqt)
[![Idiomas: 7](https://img.shields.io/badge/Idiomas-FR%20%7C%20EN%20%7C%20ES%20%7C%20DE%20%7C%20IT%20%7C%20NL%20%7C%20PT-green.svg)](#idiomas--internacionalización)

Aplicación nativa **LXQt (PyQt6)** para descubrir y proyectar tu pantalla Linux (Wayland / `labwc` o X11) en una unidad base **Barco ClickShare** (series **C, CX, CB, CSE, CS**).

![Captura de pantalla de ClickShare LXQt](docs/screenshot.png)

---

## Requisitos

| Paquete / Herramienta | Función | ¿Obligatorio? |
|---|---|---|
| `python3` + `python3-pyqt6` | Interfaz gráfica nativa LXQt | **Sí** |
| `avahi-utils` (`avahi-browse`) | Descubrimiento automático mDNS en la red local | Recomendado |
| `google-chrome` (o `chromium`) | Proyección **Google Cast** (método oficial de Barco en Linux) | Recomendado |
| `gnome-network-displays` | Proyección **Miracast (Wi-Fi Direct)** | Opcional |
| `network-manager` (`nmcli`) | Búsqueda y conexión a puntos de acceso Wi-Fi `ClickShare-*` | Opcional |
| `usbutils` (`lsusb`) | Detección de un botón USB Barco ClickShare conectado | Opcional |
| `wl-mirror` (`wl-present`) | Duplicación rápida de pantalla en Wayland / `labwc` | Opcional |

Instalación rápida en **Debian / Ubuntu**:
```bash
sudo apt-get install -y python3-pyqt6 avahi-utils network-manager usbutils gnome-network-displays wl-mirror
```

---

## Instalación

```bash
git clone https://github.com/ftiers/clickshare-lxqt.git
cd clickshare-lxqt
./install.sh
```

El script `install.sh` instala:
- el icono vectorial en `~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg`
- el lanzador en el menú **Aplicaciones** (`~/.local/share/applications/clickshare-lxqt.desktop`)

Ejecutar sin instalar:
```bash
python3 run.py
```

### Desinstalación
```bash
rm -f ~/.local/share/applications/clickshare-lxqt.desktop \
      ~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg
```

---

## Uso

1. Abre **ClickShare LXQt** desde el menú **Aplicaciones** (o `python3 run.py`).
2. **Descubrimiento automático** al iniciar (y mediante **Actualizar** / `F5`):
   - servicios **mDNS / Avahi** (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`),
   - redes **Wi-Fi `ClickShare-*`** cercanas (`nmcli`),
   - **Botón USB ClickShare** (`lsusb`, Barco VID `0600`).
3. **Si no aparece ningún equipo** (red corporativa que bloquea mDNS): introduce la dirección IP mostrada en la pantalla de la sala en **IP manual** y pulsa **Usar esta IP**.
4. **Elige un modo de proyección**:
   - **Proyectar vía Google Cast (Chrome)** *(recomendado)*: abre Google Chrome; haz clic en **⋮ → Enviar, guardar y compartir → Enviar…**, elige **Fuente: Enviar pantalla** y selecciona el equipo ClickShare.
   - **Proyectar vía Miracast (Wi-Fi Direct)**: inicia `gnome-network-displays`; selecciona la pantalla inalámbrica de la sala.
   - **Abrir interfaz Web del equipo**: abre `http://<ip>` en el navegador predeterminado.
   - **Conectar al Wi-Fi ClickShare**: se conecta vía `nmcli` al punto de acceso `ClickShare-*` seleccionado.
   - **Espejo Wayland (`wl-present`)**: duplica una pantalla o zona hacia un monitor/proyector secundario en `labwc` / wlroots.
5. Los cuadros **Ayuda → Manual de usuario** (`F1`) y **Ayuda → Acerca de** muestran la guía, la versión, el commit/build de Git, el desarrollador y la información del entorno.

---

## Idiomas / Internacionalización

Desde la **v1.2.0**, ClickShare LXQt está disponible en **7 idiomas**: `fr`, `en`, `es`, `de`, `it`, `nl`, `pt`.

- **Por defecto**: detecta automáticamente el idioma del sistema operativo (`LC_ALL`, `LC_MESSAGES`, `LANG`, `LANGUAGE`, `locale`, `QLocale`), con respaldo en **inglés (`en`)** si el idioma del sistema aún no está traducido.
- **Cambio manual**: utiliza el menú **Idioma** para cambiar de idioma al instante sin reiniciar la aplicación (preferencia guardada en `~/.config/clickshare-lxqt/config.json`).

---

## Compatibilidad por modelo

| Serie ClickShare | Google Cast (Chrome) | Miracast (Wi-Fi Direct) | Wi-Fi / Web |
|---|---|---|---|
| **C-5 / C-10** | ✅ Sí | ✅ Sí | ✅ Sí |
| **CX-20 / CX-30 / CX-50** | ✅ Sí | ✅ Sí | ✅ Sí |
| **CB Core / CB Pro** | ✅ Sí | ✅ Sí | ✅ Sí |
| **CSE-200 / CSE-800** | ⚠️ Según firmware | ⚠️ Según config. | ✅ Sí |
| **CS-100** | ❌ No | ❌ No | ✅ Solo descubrimiento / Web |

---

## Limitaciones conocidas

- **Protocolo propietario cerrado**: Barco no publica especificaciones abiertas ni un cliente Linux moderno. El protocolo nativo ClickShare (y el emparejamiento criptográfico del botón USB) es propietario y cifrado; esta aplicación no lo reimplementa.
- **Botón USB ClickShare**: se detecta su presencia (`lsusb`, Barco VID `0600`), pero el ejecutable Windows/macOS incluido no funciona de forma nativa en Linux.
- **Redes corporativas (mDNS bloqueado)**: el descubrimiento automático puede no mostrar resultados si el Wi-Fi de la sala aísla clientes o bloquea multicast mDNS. Usa **IP manual** o **Miracast (Wi-Fi Direct)**.
- **Configuración del equipo**: Google Cast y Miracast deben estar habilitados en la unidad base por el administrador de TI.

---

## Solución de problemas

- **No se encuentran dispositivos mDNS**: comprueba que Avahi esté activo:
  ```bash
  systemctl status avahi-daemon
  avahi-browse -rt _googlecast._tcp
  ```
- **Miracast no detecta nada**: verifica que el Wi-Fi esté activado y ejecuta `gnome-network-displays` desde una terminal para ver los mensajes de error.
- **La interfaz Web rechaza HTTP**: prueba `https://<ip>` en el navegador (certificados autofirmados frecuentes en equipos ClickShare).

---

## Licencia

Publicado bajo la [Licencia MIT](LICENSE).
