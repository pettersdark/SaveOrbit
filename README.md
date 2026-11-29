# SaveOrbit

**Play anywhere. Continue everywhere.**

Aplicación de detección local de partidas para Linux, diseñada para mando y Steam Big Picture / Gaming Mode. Español e inglés, temas claro y oscuro. Fase 1: **solo detección; no copia, restaura, borra ni sincroniza partidas**.

Local game-save discovery for Linux, designed for controllers and Steam Big Picture / Gaming Mode. Spanish and English; dark and light themes. Phase one is **read-only: no backup, restore, deletion or synchronization**.

## Descargar e instalar / Download and install

1. Abre [GitHub Releases](https://github.com/pettersdark/SaveOrbit/releases) y descarga `SaveOrbit-v0.1.0-linux-x86_64.tar.gz` cuando la prerelease esté publicada. / Open GitHub Releases and download the Linux x86_64 archive once the preview is published.
2. Extrae el archivo. En una terminal dentro de la carpeta `SaveOrbit`, ejecuta `./install.sh`. No uses `sudo`. / Extract it, open a terminal in the `SaveOrbit` folder and run `./install.sh`. Do not use `sudo`.
3. El instalador copia la aplicación al directorio del usuario, crea el acceso y abre SaveOrbit. Incluye Python, Qt, Ludusavi y un catálogo inicial. No necesitas instalar dependencias Python en la consola. / The installer copies the bundled application into your user directory, creates a launcher and starts it. Python, Qt, Ludusavi and an initial catalog are included.
4. En Steam, añade como juego externo el archivo **`~/.local/share/saveorbit/launch.sh`**. Usa ese acceso estable, no el ejecutable de una carpeta de versión. / In Steam, add **`~/.local/share/saveorbit/launch.sh`** as a non-Steam game. This stable launcher follows updates.

Puedes comprobar el archivo contra `SHA256SUMS` de la misma release con `sha256sum -c SHA256SUMS`. / Verify the archive with the release's `SHA256SUMS` using `sha256sum -c SHA256SUMS`.

Objetivos: SteamOS y Bazzite en x86_64. La compilación pública se prepara en Ubuntu 22.04 para evitar depender de la glibc más reciente de la máquina de desarrollo. La compatibilidad y los mandos concretos siguen pendientes de pruebas en dispositivos reales. / Targets: SteamOS and Bazzite x86_64. Public builds use Ubuntu 22.04; real-device compatibility and controller models still require validation.

[Interfaz real en español, tema oscuro](assets/screenshots/phase1-es-dark.png) · [English interface, light theme](assets/screenshots/phase1-en-light.png). Las capturas muestran una consulta real al catálogo y ausencia de partidas en la máquina de desarrollo. / Screenshots show a real catalog lookup with no local saves on the development machine.

## Primera búsqueda / First search

- Pulsa **Detectar juegos** para leer bibliotecas Steam y accesos externos. Se intenta vincular automáticamente con Ludusavi si el catálogo da una coincidencia clara. / Choose **Discover games** to read Steam libraries and external shortcuts, then attempt unambiguous Ludusavi linking.
- Puedes **Añadir juego** por nombre, confirmar candidatos o **Cambiar vinculación**. / Add a game by name, confirm candidates or change its link.
- Selecciona **Buscar partidas**. Reconocer el título no garantiza que existan archivos en tu equipo. / Select **Find saves**. Recognizing a title does not guarantee local files exist.
- Si hace falta, indica la instalación, el prefijo que contiene `drive_c` o una biblioteca Steam adicional. / If needed, choose the installation, the prefix containing `drive_c`, or an extra Steam library.
- Como alternativa, indica una carpeta manual. Sus archivos se marcan como aportados por ti, sin afirmar que Ludusavi los reconoce. / Alternatively, choose a manual folder; its files are user-provided, not confirmed by Ludusavi.

Las búsquedas funcionan sin conexión con el catálogo local. Actualízalo desde **Configuración** cuando quieras; se descarga del repositorio oficial de Ludusavi. / Discovery works offline with the local catalog. Refresh it from **Settings**, using Ludusavi's official repository.

## Mando / Controller

Cruceta o stick: mover foco. A/Intro: aceptar. B/Esc: volver. X/F5: buscar partidas. F11: alternar pantalla completa. Campos de texto y selectores de carpetas incluyen navegación por foco y teclado integrado. SDL gestiona mandos con el mapeo habitual de Linux; Steam Input puede usarse con un perfil de teclado (flechas, Intro, Esc, F5). La asignación concreta debe probarse en tu mando.

D-pad/stick: move focus. A/Enter: accept. B/Esc: back. X/F5: find saves. F11: toggle fullscreen. Text entry has a built-in keyboard and folder selection supports focus navigation. SDL uses common Linux controller mappings; Steam Input keyboard mappings are also supported. Your specific controller still needs testing.

## Actualizaciones integradas / Built-in updates

**Actualizaciones** permite buscar e instalar nuevas versiones de GitHub. La búsqueda al inicio está activada; la instalación automática es opcional y viene desactivada. El canal inicial incluye prereleases. No hay telemetría; las comprobaciones contactan con GitHub. / **Updates** can check and install GitHub releases. Startup checks are enabled; automatic installation is optional and off by default. The initial channel includes previews. No telemetry; checks contact GitHub.

El actualizador exige el SHA-256 publicado por la API de GitHub, comprueba tamaño y estructura del paquete, prueba el arranque en un entorno temporal y cambia el acceso estable de forma atómica. La versión anterior se conserva y puede recuperarse. Reinicia SaveOrbit para utilizar la nueva versión. No necesita volver a descargarla manualmente ni usar administrador. No instala si falta una verificación o el paquete no arranca. / The updater requires GitHub's SHA-256 digest, checks size and archive structure, tests startup in temporary directories, and atomically changes the stable launcher. It retains the previous version for rollback. Restart to use the update. Missing verification or failed startup keeps the current version.

Cierra tus juegos antes de instalar o recuperar versiones. Las tareas de búsqueda y actualización de SaveOrbit se serializan. Las versiones futuras con sincronización deberán integrar su estado de seguridad antes de permitir actualizaciones. / Close games before installing or rolling back. SaveOrbit serializes its search and update tasks; future synchronization must integrate its safety state.

## Datos y desinstalación / Data and removal

Configuración: `~/.config/saveorbit`; aplicación y versiones: `~/.local/share/saveorbit`; acceso: `~/.local/bin/saveorbit`. Se respetan las variables XDG. Quitar los archivos de la aplicación no exige borrar configuración ni partidas. No hay limpiador automático de copias o datos. / Settings, versioned application files and launcher use user/XDG directories. Removing application files does not require deleting settings or game saves. No automatic user-data cleanup is performed.

## Desarrollo / Development

Con Python 3.11 o superior y [uv](https://docs.astral.sh/uv/):

```sh
uv sync --frozen --extra dev
uv run python -m tools.fetch_ludusavi
uv run pytest -q
uv run python -m saveorbit --windowed
uv run python -m tools.build_release
```

En entornos sin pantalla, usa `QT_QPA_PLATFORM=offscreen` para pruebas y `--health-check`. `--no-network` desactiva las comprobaciones de actualización al iniciar; no desactiva acciones de red solicitadas desde la interfaz. El paquete distribuido no exige uv ni un Python externo. / Headless testing supports Qt offscreen and `--health-check`. `--no-network` disables startup update checks, not explicit network actions.

[Requisitos](docs/REQUIREMENTS.md) · [Arquitectura](docs/ARCHITECTURE.md) · [Diseño](docs/DESIGN.md) · [Fases](docs/ROADMAP.md) · [Seguridad](docs/SECURITY.md) · [Validación](docs/TEST_PLAN.md) · [Notas de versión](docs/RELEASE_NOTES.md)

Licencia del proyecto: [MIT](LICENSE). Las dependencias conservan sus propias licencias: [avisos](THIRD_PARTY_NOTICES.md).
