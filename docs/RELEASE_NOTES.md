SaveOrbit 0.1.1 · Instalador gráfico / Graphical installer

Español:
- Nuevo instalador AppImage con ventana gráfica, español/inglés, progreso y mensajes de error.
- Descarga, permite ejecutar el archivo si Linux lo pide, haz doble clic y pulsa Instalar. Sin terminal, sudo, extracción manual ni descarga adicional durante la instalación.
- Crea la entrada del menú y muestra el acceso estable para Steam; permite abrir SaveOrbit al terminar.
- Conserva ajustes y versión anterior, permite reabrir el instalador y bloquea la instalación si SaveOrbit está abierto. No modifica partidas.
- Las instalaciones 0.1.0 pueden actualizar desde la propia aplicación; se mantiene su paquete tar.gz compatible.
- Runtime oficial de AppImage con FUSE integrado, herramientas verificadas por SHA-256 y firma GPG del runtime.

Descarga inicial: `SaveOrbit-Installer-v0.1.1-x86_64.AppImage`. Si hace falta, Propiedades → Permisos → Es ejecutable. Añade `~/.local/share/saveorbit/launch.sh` a Steam, sin forzar Proton.

English:
- New graphical AppImage installer with Spanish/English, progress and error messages.
- Download, allow executing the file if Linux requests it, double-click and select Install. No terminal, sudo, manual extraction or extra installation download.
- Creates an application-menu entry, shows the stable Steam launcher and can open SaveOrbit after installation.
- Preserves settings and the previous version, supports reopening the installer, and refuses installation while SaveOrbit is running. Never modifies game saves.
- Existing 0.1.0 installations can update inside the app; the compatible tar.gz package remains available.
- Official AppImage runtime bundles FUSE; build tools are SHA-256 verified and the runtime's GPG signature is verified.

Initial download: `SaveOrbit-Installer-v0.1.1-x86_64.AppImage`. If needed: Properties → Permissions → Allow executing. Add `~/.local/share/saveorbit/launch.sh` to Steam without forcing Proton.

Preview limitations: game-save discovery only. Real SteamOS/Bazzite hardware, controllers and Gamescope still need device testing. AppImage extraction/startup can be tested without FUSE in development; this does not prove the device's mount policy permits direct launch.
