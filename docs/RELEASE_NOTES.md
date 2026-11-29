SaveOrbit 0.1.2 · Destino seleccionable y arranque verificado / Folder selection and verified startup

Español:
- Carpeta de instalación editable y selector gráfico; comprueba permisos, ejecución y enlaces antes de copiar.
- Actualizaciones, bloqueo de instancia y recuperación siguen la carpeta elegida. Los ajustes mantienen su ubicación y las instalaciones anteriores se conservan.
- Al cambiar de ubicación, se actualizan los accesos del usuario; vuelve a añadir a Steam el launch.sh mostrado por el instalador.
- Abrir SaveOrbit espera a que aparezca la primera ventana. Si falla, el instalador sigue abierto con detalles copiables del error.
- El proceso usa una carpeta de trabajo permanente y elimina rutas temporales del AppImage al arrancar; interfaz Qt Quick 2D por software por defecto, respetando la selección explícita de backend del usuario.

English:
- Editable installation folder with a graphical chooser; verifies write, execute and symlink support before copying.
- Updates, instance locking and rollback follow the chosen installation. Settings stay in their user directory; previous installations are preserved.
- User launchers are updated when changing folders; re-add the shown launch.sh to Steam.
- Opening SaveOrbit waits for its first rendered frame; startup failures leave the installer open with copyable error details.
- Uses a permanent working directory and removes temporary AppImage paths on launch; defaults to Qt Quick's software 2D renderer unless the user explicitly selects a backend.

Initial download: SaveOrbit-Installer-v0.1.2-x86_64.AppImage. Allow execution in file Properties if requested, double-click, choose the installation folder and install. No sudo. Discovery-only preview. Real-device validation remains necessary; the user's original startup failure is not independently reproduced without its error details.
