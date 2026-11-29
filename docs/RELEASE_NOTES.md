SaveOrbit 0.1.0 · Primera prueba / First preview

Español:
- Detección de bibliotecas Steam y accesos externos; búsqueda por nombre y vinculación con Ludusavi, automática si es inequívoca o manual si requiere confirmación.
- Exploración de partidas en modo preview, contexto Wine/Proton y carpetas manuales.
- Interfaz grande para mando, teclado integrado, temas claro/oscuro y español/inglés.
- Instalación por usuario y actualizador integrado con verificación SHA-256, prueba de arranque y recuperación de versión anterior.
- Incluye Ludusavi 0.31.0 y catálogo inicial. Sin telemetría.

Descarga el archivo Linux x86_64, extráelo y ejecuta `./install.sh` dentro de SaveOrbit. No uses sudo. Añade `~/.local/share/saveorbit/launch.sh` a Steam como juego externo. Las siguientes versiones se pueden instalar desde Actualizaciones. Consulta README para los pasos completos.

Limitaciones: solo detección; no copia, restaura ni sincroniza. La compatibilidad con SteamOS, Bazzite, Gamescope, modelos de mando y variantes de Proton requiere pruebas en equipos reales. Encontrar archivos no demuestra que el juego cargue esas partidas. Cierra los juegos antes de actualizar. La restauración previa al lanzamiento no está implementada.

English:
- Steam libraries and external shortcut discovery; title matching through Ludusavi with unambiguous automatic linking and manual confirmation.
- Read-only save scanning with Wine/Proton context and manual-folder fallback.
- Large controller-oriented interface, built-in keyboard, light/dark themes and Spanish/English.
- Per-user installation and built-in updater with SHA-256 verification, startup check and previous-version recovery.
- Bundles Ludusavi 0.31.0 and an initial catalog. No telemetry.

Download and extract the Linux x86_64 archive, then run `./install.sh` inside SaveOrbit. Do not use sudo. Add `~/.local/share/saveorbit/launch.sh` to Steam as a non-Steam game. Future versions can be installed from Updates. See README for full instructions.

Limitations: discovery only; no backup, restore or synchronization. SteamOS, Bazzite, Gamescope, specific controllers and Proton variants need real-device tests. Finding files does not prove in-game recovery. Close games before updating. Pre-launch restoration is not implemented.
