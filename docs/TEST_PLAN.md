# Plan de validación

Existe una suite automatizada y un paquete de desarrollo. La tabla siguiente conserva los escenarios de aceptación: no todos están validados en hardware real. Los resultados concretos del incremento se recogen al final; no confundir pruebas aisladas con compatibilidad en consola.

## Pruebas previstas para fase 1

| Escenario | Resultado esperado |
| --- | --- |
| Nombre exacto o normalizado inequívoco | Una asociación correcta y persistente con Ludusavi. |
| Nombre parecido o varias coincidencias | Selección explícita; no se vincula automáticamente por aproximación. |
| Sin coincidencia | Búsqueda manual; si no existe entrada, carpeta manual marcada como aportada por el usuario. |
| Dos instalaciones del mismo juego | Asociaciones/contextos independientes y selección clara. |
| Juego externo añadido a Steam | Lee su nombre/contexto sin tratar el ID del acceso como ID de catálogo. |
| Renombrar acceso o reiniciar | Conserva la asociación confirmada; permite corregirla. |
| Catálogo reconocido y archivos presentes | Muestra archivos reales de la instalación elegida. |
| Catálogo reconocido y sin archivos | Indica ausencia en el contexto explorado, sin inventar rutas confirmadas. |
| Archivos inaccesibles o resultado parcial | Explica el impedimento y distingue búsqueda incompleta de ausencia. |
| Prefijo/unidad adicional | Corrección manual y nuevo escaneo con contexto explícito. |
| Catálogo ausente / sin conexión | Explica la descarga necesaria; con caché válida permite búsqueda local. |
| Cancelación, tiempo agotado o JSON incorrecto | Interfaz responde y comunica fallo; no muestra éxito. |
| No modificación de partidas | Comparación antes/después de contenido, metadatos de escritura y configuración vigilada en directorios aislados. |
| Mando y texto | Completar todos los flujos sin ratón ni teclado físico, incluido selector de rutas. |
| Temas, idiomas y resoluciones | Sin texto cortado, foco perdido o estados dependientes solo del color. |

## Integración y equipos reales

Probar con una versión fijada de Ludusavi y un entorno aislado reproducible con archivos conocidos. Separar pruebas del adaptador con fixtures de una integración real con la herramienta. Las pruebas de catálogo sin archivos no validan detección.

Después validar en SteamOS y Bazzite desde Gaming Mode / Big Picture, con mando, teclado en pantalla, almacenamiento interno y secundario/microSD. Registrar versión de sistema, Proton, Ludusavi y paquete utilizado. Probar variantes oficial, GE y CachyOS antes de afirmar compatibilidad con cada una.

El propietario escogerá los juegos que tenga instalados. Baldur’s Gate 3 es un ejemplo de candidato, no una detección ni compatibilidad ya comprobadas.

## Registro de pruebas manuales

Para cada juego: nombre local, entrada Ludusavi, sistema y versiones, origen de instalación, contexto de unidad/prefijo, pasos, resultado esperado/obtenido y errores. Revisar rutas y datos privados antes de compartir el registro.

No se debe pedir al usuario que mueva o borre sus únicas partidas para probar el escáner. La prueba posterior de copia/restauración usará partidas prescindibles, copia independiente y control de Steam Cloud/otros sincronizadores. Verificar hashes es necesario, pero la carga correcta dentro del juego requiere una prueba adicional real.

## Condiciones para una prerelease

Resultados de pruebas automatizadas e integración revisados, paquete reproducible con integridad comprobable, instrucciones de instalación como usuario y límites de compatibilidad explícitos. Se podrá publicar como preliminar para pruebas en equipos aún no validados, sin afirmar soporte completo. No publicar una versión como terminada antes de las evidencias correspondientes.

## Evidencia del primer incremento (2026-11-29)

- 22 pruebas automatizadas pasan en Linux de desarrollo: Steam y acceso externo en una biblioteca secundaria de prueba; persistencia de vinculación; CLI real Ludusavi preview con archivos conocidos sin alterarlos; títulos desconocidos/ambiguos, cancelación y errores; rechazo de enlaces en carpetas manuales; idiomas, temas, foco, activación, teclado en QML y navegación/paginación de archivos dentro de su diálogo; paquetes maliciosos/checksums incorrectos; instalación versionada, fallo de arranque y rollback.
- Catálogo oficial descargado por HTTPS y validado; consulta de ejemplo Baldurs Gate 3 se verifica por separado de la existencia de partidas. No hay juegos reales instalados en esta máquina.
- Arranque QML fuera de pantalla, capturas de interfaz en ambos idiomas/temas y compilación de desarrollo PyInstaller; instalación de usuario y arranque del binario congelado verificados en directorios aislados; las pruebas de dispositivo, mando físico, Gamescope, prefijos reales y microSD siguen pendientes.
- La actualización remota real entre dos releases publicadas requiere evidencia adicional; los flujos de verificación/instalación se prueban con paquetes aislados. No se ha probado todavía una actualización en SteamOS/Bazzite.

## 0.1.1: instalador gráfico

29 pruebas automatizadas en desarrollo: se añaden actualización desde 0.1.0, conservación de ajustes y versión anterior, reinstalación de accesos, rechazo de accesos ajenos y versiones inferiores, limpieza del entorno al abrir el proceso instalado, idiomas/progreso de la ventana, bloqueo de aplicación abierta y protección ante Escape durante la instalación. Publicación y prueba del AppImage distribuido se verifican aparte. La compatibilidad física de SteamOS/Bazzite sigue pendiente.

## 0.1.2

39 pruebas automatizadas en desarrollo. Se añaden selección real del destino de la ventana, rutas con espacios/caracteres especiales, cambio de carpeta sin borrar la anterior, actualización y rollback sin destino explícito desde un binario ubicado fuera de XDG, rechazo de destinos no vacíos/solapados, permisos y noexec, detalles del fallo de arranque, conservación de la ventana ante error y primer fotograma de una aplicación real en proceso separado. Las pruebas simuladas de permisos no acreditan el estado del equipo del usuario. El fallo original tras instalar no se ha reproducido en su sistema; la nueva versión aporta diagnóstico visible.
