# Arquitectura propuesta

Primer incremento implementado con Python >=3.11, PySide6 6.8.3, pygame-ce 2.5.6, SQLite, vdf 3.4, PyYAML 6.0.3 y Ludusavi 0.31.0. Dependencias bloqueadas en uv.lock. La compatibilidad con equipos reales todavía requiere validación.

| Área | Propuesta | Justificación |
| --- | --- | --- |
| Núcleo | Python 3.11 o superior | Integración con archivos, procesos y herramientas externas; mantener reglas fuera de la interfaz. |
| Aplicación completa | PySide6, Qt Quick / QML | Navegación por foco, pantalla completa y diseño para mando; validar Gamescope y entrada de texto. |
| Estado local | SQLite | Asociaciones, instalaciones y preferencias con transacciones. Los escaneos conservan fecha y contexto para evitar mostrar datos antiguos como actuales. |
| Catálogo y detección | Ludusavi mediante CLI con salida estructurada | Reutilizar su catálogo y resolución de rutas. Evitar un segundo motor parcial de expansión de rutas. |
| Almacenamiento futuro | Rclone detrás de adaptadores | OneDrive y NAS/SMB en fase 2. No exponer proveedores sin implementar. |
| Decky futuro | TypeScript / React con herramientas vigentes de Decky | Integración con su interfaz y reutilización del mismo núcleo. |
| Validación futura | pytest y pruebas de interfaz Qt; Vitest para Decky | Separar reglas, integración y comportamiento visible. |

## Separación de responsabilidades

La interfaz solicita descubrir juegos, buscar coincidencias, confirmar una vinculación y escanear. El núcleo gestiona instalaciones, asociaciones y estados; el adaptador Ludusavi ejecuta operaciones de consulta/preview y valida su respuesta. La persistencia guarda únicamente el estado de SaveOrbit.

En fase 1 el núcleo se ejecuta dentro de la aplicación, con trabajo bloqueante en un hilo de trabajo y resultados transferidos a Qt mediante señales. Un bloqueo de instancia evita dos aplicaciones simultáneas. Un servicio compartido por usuario y comunicación por socket Unix se evaluarán al incorporar clientes simultáneos. No instalar un demonio solo por anticipar Decky.

## Modelo conceptual

- **Instalación:** identificador local estable, nombre visible, origen, ubicación y prefijo, cuando se conozcan.
- **Vinculación:** instalación, entrada canónica del catálogo, origen automático/manual, confirmación y versión del catálogo utilizada.
- **Escaneo:** instalación y vinculación utilizadas, fecha, estado, archivos, tamaños y advertencias.
- **Ubicación manual:** selección explícita del usuario, separada de las reglas oficiales y sin autorización implícita para restaurar.

Los nombres son etiquetas, no identificadores únicos. Un cambio de nombre no debe borrar una vinculación manual confirmada. Un cambio o desaparición de entrada en el catálogo requiere revisión, no una nueva asociación silenciosa.

## Contrato a validar con Ludusavi

Comprobar una versión estable concreta, su licencia y sus esquemas reales antes de fijar el adaptador. Investigar la búsqueda de títulos y la exploración en modo preview/JSON. Verificar que el modo elegido no copia partidas ni sincroniza; desactivar operaciones remotas implícitas y aislar la configuración de SaveOrbit de la configuración personal de Ludusavi.

Ejecutar sin shell, con argumentos separados, límites de tiempo, cancelación y errores explícitos. Un código de salida correcto no demuestra un escaneo completo: revisar errores y exclusiones por juego/archivo. No considerar cero archivos como éxito funcional.

## Instalación y distribución previstas

Objetivo inicial Linux x86_64 para los equipos de prueba. Paquete de usuario sin modificar el sistema base de SteamOS/Bazzite; evaluar dependencias Qt y compatibilidad de glibc antes de escoger AppImage, archivo portátil u otro formato. No depender del Python del sistema en el paquete distribuido.

Guardar configuración y estado en rutas XDG de usuario. El acceso desde Steam será inicialmente manual, documentado; no alterar accesos de Steam sin una función posterior específica. Steam Input puede mapear el mando a acciones de teclado; probar también cómo se resolverá la entrada fuera de Steam y el teclado en pantalla. No prometer soporte de mando solo por usar QML.

La nube permitirá pruebas automatizadas e integración aislada. Gamescope, mando, rutas reales y solicitudes de privilegios requieren pruebas en SteamOS/Bazzite. Las decisiones de empaquetado, versiones, licencia y publicación siguen pendientes.

## Paquete y actualizador implementados

PyInstaller 6.16.0 onedir, con bibliotecas dinámicas reemplazables, Python, Ludusavi, catálogo inicial y avisos de licencia. Se distribuye un tar.gz sin enlaces internos. La compilación pública usa Ubuntu 22.04 / Python 3.11. La compilación de desarrollo en Debian 13 no acredita compatibilidad con SteamOS.

Instalación en rutas XDG del usuario: versiones bajo `saveorbit/releases`, enlaces `current`/`previous`, acceso estable `launch.sh` y entrada de escritorio. Datos y SQLite permanecen fuera de las carpetas de versión. El lanzador recupera la versión anterior si una nueva termina con un error de arranque; no trata un cierre normal o una segunda instancia como fallo.

El actualizador consulta únicamente releases del repositorio pettersdark/SaveOrbit, exige nombre/plataforma/versión, tamaño y digest SHA-256 de la API oficial de GitHub. Rechaza rutas de escape, enlaces y entradas especiales en el archivo. La prueba de arranque usa rutas XDG temporales y verifica la versión del binario antes de cambiar el enlace actual. Un error conserva la versión existente. Los checksums se apoyan en la confianza HTTPS y del repositorio GitHub; no equivalen a una firma independiente del mantenedor.

La consulta al iniciar está activada. La instalación automática es opcional y viene desactivada. Las tareas de la aplicación se serializan; cierra los juegos antes de actualizar. El motor de sincronización futuro deberá aportar sus bloqueos antes de permitir actualizaciones.

Licencia elegida para el nuevo código: MIT, permisiva y compatible con el objetivo de proyecto abierto. Las dependencias mantienen sus licencias, incluidas las obligaciones de Qt/SDL; ver THIRD_PARTY_NOTICES.md.

## Instalador 0.1.1

AppImage de instalación con el payload completo de la aplicación y ventana Qt Widgets bilingüe. Copia/validación en un hilo de trabajo; no permite cerrar por Escape durante la operación. Reutiliza instalación versionada y prueba de arranque aislada del actualizador. Comprueba accesos preexistentes, espacio libre, versión y bloqueo de aplicación abierta. Los procesos lanzados después de instalar no heredan las bibliotecas temporales del AppImage.

Se conserva el tar.gz para que el actualizador de 0.1.0 pueda instalar esta versión. El AppImage es para la instalación inicial, no el acceso que se añade a Steam. El runtime oficial incluye FUSE estático; el sistema sigue necesitando permitir montajes FUSE para ejecución directa. Las pruebas en nube usan también el modo oficial de extracción y ejecución.

## Instalación configurable (0.1.2)

`installation_dir` se resuelve desde el ejecutable instalado bajo releases/version, o desde un acceso de SaveOrbit validado. Es independiente de `data_dir` y `config_dir`; no cambiar rutas XDG para mover binarios. Actualizador, rollback y bloqueo usan esa instalación. El selector exige un destino vacío o gestionado por SaveOrbit, fuera del payload, que permita escribir, ejecutar y crear enlaces. Al cambiar de raíz se conservan los archivos anteriores y se retargetean solo accesos reconocidos como propios. Steam debe apuntar al nuevo launch.sh.

El instalador abre un proceso independiente desde una carpeta permanente, limpia las rutas Qt temporales del AppImage y espera una confirmación privada emitida tras el primer fotograma. Los fallos incluyen stderr en detalles visibles. Qt Quick utiliza software para esta interfaz 2D por defecto; los valores de backend definidos por el usuario se respetan.
