<p align="center"><img src="assets/branding/logo-reference.svg" width="112" height="112" alt="SaveOrbit logo"></p>

# SaveOrbit

**Play anywhere. Continue everywhere.**

Aplicación de detección local de partidas para Linux, diseñada para mando y Steam Big Picture / Gaming Mode. Español e inglés, temas claro y oscuro. Fase 1: **solo detección; no copia, restaura, borra ni sincroniza partidas**.

Local game-save discovery for Linux, designed for controllers and Steam Big Picture / Gaming Mode. Spanish and English; dark and light themes. Phase one is **read-only: no backup, restore, deletion or synchronization**.

## Descargar e instalar / Download and install

1. Descarga **`SaveOrbit-Installer-v0.1.2-x86_64.AppImage`** desde [GitHub Releases](https://github.com/pettersdark/SaveOrbit/releases/tag/v0.1.2). / Download the AppImage installer from GitHub Releases.
2. Si Linux lo solicita, abre **Propiedades → Permisos** y marca **Es ejecutable / Permitir ejecutar como programa**. / If needed, open **Properties → Permissions** and allow executing the file as a program.
3. Haz doble clic, elige **Español** o **English** y pulsa **Elegir carpeta…** si quieres cambiar el destino y después **Instalar**. Cierra SaveOrbit si ya está abierto. No necesitas terminal, sudo, extracción manual ni conexión para instalar. / Double-click, choose your language, select **Choose folder…** if needed, then **Install**. Close an existing SaveOrbit session first. No terminal, sudo, manual extraction or connection is needed for installation.
4. Al terminar, pulsa **Abrir SaveOrbit**. También tendrás una entrada en el menú de aplicaciones. Puedes eliminar el instalador descargado después. / Select **Open SaveOrbit** when finished; an application-menu entry is also created. The downloaded installer can then be removed.
5. Para Big Picture, añade a Steam como juego externo el archivo **`launch.sh` de la carpeta elegida**, cuya ruta completa muestra el instalador (por defecto `~/.local/share/saveorbit/launch.sh`). Si cambias de ubicación, actualiza el acceso de Steam; la instalación anterior se conserva. No fuerces Proton para SaveOrbit, que es una aplicación Linux nativa. / For Big Picture, add the `launch.sh` shown by the installer to Steam as a non-Steam game; update its path if you change folders; do not force Proton for this native Linux app.

**Si ya tienes una versión anterior instalada:** puedes pasar a 0.1.2 desde **Actualizaciones**, sin descargar el instalador de nuevo. Se conserva el formato tar.gz que utiliza ese actualizador. / **Already using an earlier version?** Update inside SaveOrbit; the updater's tar.gz format remains available.

`SHA256SUMS` contiene los checksums de ambos archivos publicados. El paquete incluye Python, Qt, Ludusavi y un catálogo inicial. / `SHA256SUMS` contains both published asset checksums. Python, Qt, Ludusavi and an initial catalog are bundled.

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

Configuración: `~/.config/saveorbit`; aplicación y versiones: la carpeta elegida (por defecto `~/.local/share/saveorbit`); acceso: `~/.local/bin/saveorbit`. Se respetan las variables XDG. Quitar los archivos de la aplicación no exige borrar configuración ni partidas. No hay limpiador automático de copias o datos. / Settings, versioned application files and launcher use user/XDG directories. Removing application files does not require deleting settings or game saves. No automatic user-data cleanup is performed.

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

## Si no abre después de instalar / If it does not open after installation

El instalador 0.1.2 espera a que SaveOrbit dibuje su primera ventana. Si falla, permanece abierto y permite **Mostrar detalles del error**. Copia ese texto para diagnosticarlo; no asumir que todos los fallos se deben a la carpeta. Se comprueba que el destino permita escritura, ejecución y enlaces antes de copiar. La aplicación usa un renderizador 2D por software salvo configuración explícita del usuario.

The installer waits for SaveOrbit's first rendered frame. On failure it stays open with **Show error details**. Copy those details for diagnosis. The selected location must support writing, execution and symbolic links. Updates and rollback follow the running installation, independently of the settings directory. Existing files are preserved when choosing a new location.
