# AGENTS.md — SaveOrbit

## 1. Propósito y uso de este documento

Este es el documento de referencia para desarrollar SaveOrbit. Colocarlo en la raíz del proyecto y leerlo antes de implementar o modificar funcionalidades. Mantener las decisiones de producto, arquitectura, seguridad e identidad visual aquí descritas durante las distintas sesiones de Codex.

Este archivo consolida las decisiones recuperadas de la conversación «Crear aplicación mueve partidas» y las revisiones posteriores del propietario. Las propuestas que no quedaron cerradas se identifican como tales. No presentar una tecnología, un recurso gráfico o una capacidad pendiente de validar como si ya existiera.

Si una petición posterior del propietario cambia una decisión, aplicar esa petición y actualizar este documento y la documentación afectada para mantenerlos coherentes. Ante dudas de implementación rutinarias, avanzar con una solución razonable dentro del alcance. Consultar antes de cambiar el alcance, comprometer la seguridad de las partidas o tomar una decisión de producto que no pueda deducirse de lo acordado.

## 2. Producto y prioridades

- **Nombre:** SaveOrbit.
- **Repositorio propuesto:** `saveorbit`.
- **Eslogan:** `Play anywhere. Continue everywhere.`
- **Modelo:** aplicación gratuita y de código abierto, con repositorio público.
- **Objetivo:** detectar, respaldar, sincronizar y restaurar partidas guardadas entre equipos compatibles, usando almacenamiento del usuario.
- **Plataformas iniciales:** SteamOS y Bazzite.
- **Primera interfaz:** aplicación completa, preparada para añadirse a Steam como juego externo y abrirse desde Gaming Mode / Big Picture, totalmente manejable con mando. También utilizable desde escritorio.
- **Interfaz posterior:** plugin de Decky Loader para acceso rápido, estados y automatizaciones, desarrollado en la fase 3.
- **Prioridad principal:** fiabilidad y protección de las partidas. Después, automatización e interfaz clara.
- **Privacidad:** sin telemetría y sin servidores propios de SaveOrbit.

No ampliar la versión 1.0 con funcionalidades adicionales sin una petición del propietario. El alcance acordado ya es amplio.

### Plan vigente y límite de la tarea actual

El propietario ha revisado el orden: **fase 1, detección local con una aplicación visual para mando; fase 2, sincronización con OneDrive y NAS/SMB; fase 3, Decky**. Google Drive permanece como posibilidad del alcance original, aplazada y sin prioridad de implementación actual. No confundir la primera versión de prueba con la versión 1.0 completa.

El propietario ha dado el «go» para implementar la fase 1. Para 0.1.2 ha pedido elegir la carpeta de instalación y resolver el fallo de apertura posterior a instalar; no asumir que la carpeta sea la causa sin evidencia. El instalador debe esperar el primer fotograma y conservar los errores visibles. Para 0.1.1 ha solicitado un instalador gráfico descargable de GitHub, sin extracción manual ni terminal, manteniendo actualizaciones y ajustes. Ha añadido como requisito de esta primera entrega: descarga/instalación inicial desde GitHub, opción de actualizaciones integradas para no descargar manualmente cada nueva versión, y español e inglés. El logo está aprobado; conservar la identidad y el diseño preparado como base. El código, empaquetado y CI están autorizados. No extender a sincronización o restauración todavía.

En fase 1, vincular el nombre de cada juego con Ludusavi si hay una coincidencia clara; pedir confirmación ante ambigüedad y permitir búsqueda/vinculación manual cuando falle. Conservar la vinculación y permitir corregirla. Reconocer una entrada del catálogo no demuestra que existan sus partidas en el equipo. La detección es de solo lectura respecto de partidas y configuraciones de Steam; no restaurar, sincronizar, borrar ni modificar partidas.

La primera aplicación debe tener menús grandes, foco visible, navegación completa con mando y teclado en pantalla. Solicitar privilegios solo para operaciones concretas que realmente los requieran; validar su funcionamiento en Gaming Mode. La detección ordinaria no debe requerir administrador.

Documentación de preparación: [README](README.md), [requisitos](docs/REQUIREMENTS.md), [arquitectura propuesta](docs/ARCHITECTURE.md), [diseño propuesto](docs/DESIGN.md), [fases](docs/ROADMAP.md), [seguridad](docs/SECURITY.md) y [pruebas previstas](docs/TEST_PLAN.md).

## 3. Alcance de la versión 1.0

### Plataformas y detección

- Compatibilidad con SteamOS y Bazzite.
- Integración con Decky Loader y aplicación de escritorio complementaria.
- Detección automática de juegos externos a Steam.
- Detección de prefijos de Proton y resolución de las rutas de partidas dentro de ellos.
- Compatibilidad con Proton oficial, Proton GE y Proton CachyOS.
- Juegos instalados en unidades secundarias y tarjetas microSD.
- Integración con Ludusavi para la detección y copia de partidas.
- Base de datos propia complementaria para rutas adicionales no cubiertas por Ludusavi.
- Aprendizaje de ubicaciones desconocidas. Su mecanismo concreto está pendiente de definir; no asumir que un directorio contiene partidas sin validación.

### Almacenamiento y sincronización

Estas capacidades corresponden a fases posteriores a la detección local.

- OneDrive (prioridad actual de fase 2).
- Google Drive (aplazado; procede del alcance original).
- NAS mediante SMB.
- Rclone como motor de acceso al almacenamiento.
- Descarga y restauración automática al iniciar un juego, cuando proceda.
- Copia local y sincronización automática al cerrar un juego.
- Funcionamiento sin conexión, con operaciones pendientes que se procesan al recuperarla.
- Detección de conflictos y conservación de las dos versiones.
- Historial de partidas y restauración de versiones anteriores.
- Verificación de integridad mediante hashes.
- Transferencia de archivos modificados para reducir trabajo y tráfico innecesarios.

### Experiencia, distribución y mantenimiento

- Notificaciones en Gaming Mode.
- Interfaz clara, en castellano e inglés.
- Temas claro y oscuro.
- Instalador gráfico y desinstalador.
- Inicio automático de SaveOrbit al encender el equipo.
- Actualizaciones automáticas desde GitHub, aplicadas únicamente cuando sea seguro.
- Actualización de la base de datos de juegos y de los datos de Ludusavi utilizados por SaveOrbit.
- Recuperación de la versión anterior si una actualización falla.
- Exportación de logs para comunicar incidencias en GitHub.
- Manejo correcto de suspensión y reanudación de las consolas portátiles.

## 4. Fuera de la versión inicial

- Dropbox: previsto para versiones futuras.
- Google Drive: aplazado respecto de los proveedores prioritarios de fase 2.
- Windows y otros sistemas: versiones futuras.
- Nextcloud y WebDAV: posibles ampliaciones, sin compromiso de implementación.

Diseñar proveedores modulares que permitan ampliar el almacenamiento sin modificar el núcleo. No exponer proveedores futuros como si funcionaran.

## 5. Arquitectura acordada

Separar el motor compartido, los proveedores de almacenamiento y las interfaces. Decky y Desktop deben utilizar las mismas reglas de detección, sincronización, historial y protección de datos.

| Componente | Responsabilidad |
| --- | --- |
| SaveOrbit Core | Detección de juegos y prefijos, integración con Ludusavi, rutas complementarias y coordinación de operaciones. |
| SaveOrbit Cloud | Acceso mediante Rclone a OneDrive y NAS/SMB, sincronización, colas pendientes y protección frente a conflictos. |
| SaveOrbit Decky | Interfaz principal en Gaming Mode, control con mando, estados, notificaciones y automatizaciones vinculadas al juego. |
| SaveOrbit Desktop | Aplicación completa desde fase 1, abierta desde Steam o escritorio y manejable con mando; detección, configuración y diagnóstico. |
| SaveOrbit Installer & Updater | Instalación gráfica, desinstalación, actualizaciones desde GitHub y recuperación tras fallos. |

### Ludusavi y rutas complementarias

- Usar Ludusavi como base de detección de partidas; no duplicar innecesariamente su catálogo.
- Mantener separadas las rutas adicionales propias para poder actualizar el catálogo de Ludusavi sin perderlas.
- Resolver las rutas con el contexto real del juego, el usuario, el prefijo de Proton y la unidad de instalación.
- Definir y documentar cómo se registra, confirma y reutiliza una ubicación aprendida antes de activar ese mecanismo automáticamente.

### Rclone y proveedores

- Encapsular Rclone detrás de una interfaz de almacenamiento común.
- Implementar primero OneDrive y NAS/SMB en fase 2. Google Drive queda aplazado.
- Contemplar desde la arquitectura el cambio de proveedor sin perder las partidas. La migración fue propuesta en la conversación; su flujo y su inclusión completa en 1.0 no quedaron cerrados.
- No confundir sincronización de partidas con un espejo destructivo de carpetas. Definir expresamente la política de borrados.

### Decisiones técnicas que no quedaron cerradas

Se han recomendado Python para el núcleo, PySide6/Qt Quick/QML para la aplicación completa, SQLite para estado local, y TypeScript/React para Decky. Se han adoptado en el primer incremento, sin atribuir estas elecciones a acuerdos históricos ni dar por validada la compatibilidad en dispositivos reales. La primera entrega usa un núcleo dentro del proceso de interfaz, paquete PyInstaller onedir, instalación versionada por usuario y licencia MIT; esquema de historial y comunicación entre procesos para Decky siguen pendientes. Las versiones exactas se fijarán al iniciar la implementación con evidencia de compatibilidad.

Al iniciar la implementación, inspeccionar primero el repositorio. Si está vacío, elegir y documentar una solución compatible con SteamOS, Bazzite y Decky, justificando las decisiones relevantes. No atribuir estas elecciones a acuerdos previos.

## 6. Automatizaciones requeridas

| Evento | Comportamiento esperado |
| --- | --- |
| Encender el equipo | Iniciar SaveOrbit automáticamente. |
| Detectar un juego nuevo | Buscar sus partidas mediante Ludusavi, los prefijos y las rutas complementarias. |
| Iniciar un juego | Comprobar la versión disponible y descargar/restaurar cuando proceda, antes de que el juego lea sus partidas. |
| Cerrar un juego | Crear una copia local consistente y sincronizarla. |
| Perder la conexión | Conservar la copia local y registrar el trabajo pendiente. |
| Recuperar la conexión | Reconciliar versiones y procesar operaciones pendientes sin sobrescribir conflictos. |
| Detectar un conflicto | Proteger ambas partidas y notificar al usuario. |
| Publicarse una versión nueva | Comprobar la actualización y aplicarla cuando sea seguro. |
| Actualizar los datos de Ludusavi | Renovar la base utilizada para detectar partidas. |
| Fallar una actualización | Recuperar la versión anterior y conservar los datos del usuario. |
| Suspender o reanudar el equipo | Mantener un estado recuperable y continuar de forma segura. |

### Validación crítica: inicio de juegos

La conversación dejó pendiente validar técnicamente la interceptación del lanzamiento desde Gaming Mode. No se puede prometer una restauración previa solo porque se detecte que un proceso ya ha arrancado.

Investigar y probar el mecanismo real antes de dar esta capacidad por terminada. La restauración debe concluir antes de que el juego lea la partida. Nunca restaurar sobre archivos que un juego activo pueda estar escribiendo. Si la plataforma no permite garantizarlo, documentar la limitación y acordar una alternativa segura; no ocultarla detrás de un estado de éxito.

## 7. Protección de partidas y credenciales

Las siguientes reglas concretan la prioridad acordada de evitar la pérdida de partidas:

1. **Conservar antes de sustituir.** Crear una copia recuperable antes de restaurar o reemplazar una partida existente.
2. **Conflictos sin pérdida.** Conservar ambas versiones cuando haya cambios incompatibles. No decidir únicamente por la fecha del archivo ni sobrescribir silenciosamente.
3. **Integridad verificable.** Validar los archivos mediante hashes antes de considerar una copia o transferencia completada.
4. **Restauración consistente.** Preparar y validar la restauración antes de sustituir los archivos activos. Una interrupción no debe dejar al usuario sin una versión recuperable.
5. **Operaciones coordinadas.** Evitar que dos interfaces, automatizaciones o procesos restauren y sincronicen simultáneamente la misma partida.
6. **Sin conexión.** Una caída de red no debe impedir conservar una copia local. La reanudación debe comprobar los cambios remotos antes de enviar operaciones pendientes.
7. **Historial protegido.** Definir y documentar la retención antes de implementar limpieza automática; no inventar un plazo ni eliminar versiones de forma inesperada.
8. **Credenciales protegidas.** Guardar los secretos de OneDrive, NAS y futuros proveedores de forma apropiada para el sistema. No incluirlos en el repositorio, logs, capturas ni exportaciones de diagnóstico.
9. **Actualizaciones seguras.** No actualizar mientras se juega o se sincroniza. Conservar una vía de recuperación tras una actualización fallida.
10. **Desinstalación segura.** Conservar partidas y copias de seguridad. No borrar datos del usuario como parte de una limpieza genérica.
11. **Errores visibles.** Informar de fallos, partidas sin ruta conocida, proveedores desconectados y operaciones pendientes. Mostrar éxito solo tras verificarlo.
12. **Diagnóstico privado.** Revisar y depurar los logs exportables para evitar filtraciones de secretos y datos personales innecesarios.

Las políticas exactas de resolución de conflictos, retención, borrados y recuperación deben quedar documentadas y probadas antes de habilitar acciones automáticas que dependan de ellas.

## 8. Interfaz y experiencia de usuario

### Principios

- Interfaz sencilla, clara y sin saturación de opciones.
- Uso completo con mando tanto en la aplicación completa desde fase 1 como en Decky, con foco visible y navegación predecible.
- Aplicación completa añadible a Steam como juego externo, accesible desde Gaming Mode / Big Picture; no exigir cambiar al escritorio para tareas ordinarias de administración avanzada.
- Menús grandes, textos legibles y entrada de texto accesible con mando; validar teclado en pantalla y foco bajo Gamescope.
- Castellano e inglés desde la estructura inicial de textos.
- Temas claro y oscuro con contraste y legibilidad adecuados.
- Estados comprensibles de sincronización, conexión, progreso, errores y conflictos.
- No usar cifras de ejemplo o conexiones simuladas como datos reales en la aplicación terminada.

### Pantalla principal de Decky

Tomar como referencia funcional el prototipo descrito en la conversación:

- Logo, nombre **SaveOrbit** y eslogan.
- Estado principal, por ejemplo «Todo sincronizado», solo cuando corresponda.
- Última sincronización.
- Proveedor seleccionado y su estado de conexión.
- Número de juegos detectados y sincronizados.
- Acción principal **Sincronizar ahora**.
- Accesos a **Mis juegos**, **Historial de partidas**, **Almacenamiento**, **Configuración** y **Actualizaciones**.
- Versión real de la aplicación.

Los valores «24 juegos», «hace 2 minutos» y «v1.0.0» de la referencia eran ilustrativos. No son datos del proyecto ni una versión publicada.

### Configuración del almacenamiento

En fase 1 no mostrar conexiones de almacenamiento como disponibles. En fase 2 ofrecer inicialmente estas dos opciones:

- **OneDrive:** sincronización desde cualquier lugar.
- **NAS / SMB:** almacenamiento privado en red.

Guiar al usuario hasta una conexión verificable y mostrar su estado real. Separar claramente los prototipos visuales de las conexiones implementadas.

## 9. Identidad visual

- **Nombre escrito:** SaveOrbit, respetando las mayúsculas.
- **Logo aprobado por el propietario:** una órbita con flechas de sincronización; conservar el SVG de referencia. Preparar después variantes de icono y favicon, comprobando legibilidad a tamaños pequeños.
- **Paleta:** azul eléctrico, cian y violeta.
- **Estética:** futurista y minimalista.
- **Eslogan exacto:** `Play anywhere. Continue everywhere.`
- El prototipo destacaba «Orbit» dentro del nombre.

La referencia SVG recuperada utiliza un círculo con degradado cian/azul/violeta, una órbita elíptica inclinada y flechas blancas de sincronización. Los colores presentes en esa referencia son `#00CDEB`, `#087DF5`, `#692DE8` y `#00BDEB`. Son valores de la referencia de marca; la aprobación del logo no implica que exista un sistema de diseño completo aprobado.

### SVG de referencia recuperado

Este SVG está incluido en la conversación y es la referencia del logo aprobado por el propietario. No equivale a disponer de todos los archivos originales o de variantes finales para producción.

```svg
<svg viewBox="0 0 80 80" width="48px" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="orbitg" x1="0" y1="0" x2=".7" y2="1">
      <stop stop-color="#00CDEB" />
      <stop offset=".5" stop-color="#087DF5" />
      <stop offset="1" stop-color="#692DE8" />
    </linearGradient>
  </defs>
  <circle cx="40" cy="40" r="26" fill="url(#orbitg)" />
  <ellipse cx="40" cy="40" rx="38" ry="13" transform="rotate(-27 40 40)"
    fill="none" stroke="#00BDEB" stroke-width="4" />
  <path d="M26 36 A15 15 0 0 1 52 29 L57 35 M57 25 L57 35 L47 35 M54 44 A15 15 0 0 1 28 51 L23 45 M23 55 L23 45 L33 45"
    stroke="white" stroke-width="3.5" fill="none"
    stroke-linecap="round" stroke-linejoin="round" />
</svg>
```

Conservar los originales cuando se aporten. No afirmar que existen `logo-original.png`, las variantes clara/oscura o el icono final si todavía no están en el repositorio. La tipografía y los detalles finales de los mockups no quedaron fijados en el texto recuperado.

## 10. Estructura inicial propuesta

Esta es la organización propuesta en la conversación. Adaptar los detalles a las tecnologías elegidas sin perder la separación de responsabilidades.

```text
SaveOrbit/
├── AGENTS.md
├── README.md
├── docs/
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── DESIGN.md
│   ├── ROADMAP.md
│   └── SECURITY.md
├── assets/
│   ├── branding/
│   │   ├── logo-original.png
│   │   ├── logo-light.svg
│   │   ├── logo-dark.svg
│   │   └── app-icon.svg
│   └── mockups/
├── core/
├── decky/
├── desktop/
├── installer/
├── tests/
└── .github/
    └── workflows/
```

Los nombres de recursos gráficos indican sus destinos previstos; no crear archivos vacíos para simular que se dispone de ellos.

### Documentación esperada

- `README.md`: propósito, estado real, plataformas, instalación y uso.
- `docs/REQUIREMENTS.md`: requisitos, alcance y criterios de aceptación.
- `docs/ARCHITECTURE.md`: componentes, interfaces, dependencias y decisiones técnicas.
- `docs/DESIGN.md`: identidad visual, navegación, estados y accesibilidad.
- `docs/ROADMAP.md`: fases, avances y cuestiones pendientes.
- `docs/SECURITY.md`: credenciales, copias, integridad, conflictos, restauración, actualización y desinstalación.

## 11. Orden de desarrollo acordado

1. **Preparación completada:** documentación y propuesta visual; el propietario ha autorizado la implementación.
2. **Fase 1 — detección local:** aplicación completa visual, preparada para mando y Big Picture; descubrir juegos, vincular con Ludusavi, confirmar ambigüedades, buscar partidas y guardar correcciones manuales. Entregar una versión preliminar descargable de GitHub cuando esté validada.
3. **Fase 2 — sincronización:** OneDrive y NAS/SMB. Antes de permitir escrituras remotas o restauraciones, validar copia local, hashes, conservación del estado anterior, conflictos y recuperación. La prueba local de copia/restauración solicitada anteriormente sigue pendiente; no está implementada ni se incluye en el primer entregable de solo detección.
4. **Fase 3 — Decky:** interfaz rápida e integración con Gaming Mode, reutilizando el núcleo; automatizaciones solo tras validar su seguridad.

La instalación inicial por usuario y las actualizaciones integradas son ahora requisitos explícitos de fase 1. Instalador gráfico completo y demás capacidades de 1.0 se planificarán según dependencias y evidencias; no se anuncian como disponibles sin validación.

Investigar pronto la interceptación segura del lanzamiento de juegos. Esta investigación no autoriza a incorporar restauración automática a la fase 1.

## 12. Forma de trabajar y validación

- Inspeccionar el estado del proyecto antes de crear o reemplazar archivos; conservar el trabajo existente.
- Implementar incrementos verificables, respetando la prioridad de fiabilidad.
- Mantener las reglas críticas en componentes compartidos para que Decky y Desktop se comporten igual.
- Trabajar con partidas de prueba y directorios aislados durante el desarrollo. No experimentar con las únicas copias del usuario.
- Probar los cambios relevantes de copia, sincronización, restauración, conflictos y actualizaciones. Una maqueta visual no valida estas capacidades.
- No declarar compatibilidad con una plataforma o variante de Proton sin evidencias; distinguir pruebas automatizadas, integración y validación en equipo real.
- Documentar dependencias, versiones soportadas y requisitos de instalación según se validen.
- No introducir telemetría, servidores propios ni proveedores fuera del alcance sin una nueva decisión del propietario.
- No publicar, distribuir ni anunciar una versión como terminada hasta que las capacidades anunciadas estén verificadas.
- Al finalizar una tarea, explicar brevemente qué funciona, qué se ha comprobado y qué sigue pendiente.

### Escenarios de aceptación para las capacidades críticas

Antes de considerar lista la versión 1.0, verificar al menos:

- Detección de juegos, prefijos y partidas en SteamOS y Bazzite, incluidas unidades secundarias y microSD.
- Lectura y escritura verificadas con OneDrive y NAS/SMB; Google Drive solo cuando se incorpore a una versión posterior.
- Restauración antes de que el juego lea sus partidas, mediante un mecanismo realmente validado.
- Copia consistente al cerrar el juego y transferencia de los cambios.
- Juego sin conexión y reconciliación al volver a conectarse.
- Cambios divergentes en dos equipos sin pérdida de ninguna versión.
- Historial y recuperación de una partida anterior con copia previa de la actual.
- Interrupciones de red, suspensión, reanudación y fallos de proceso sin pérdida de la última copia recuperable.
- Actualizaciones aplazadas mientras se juega o sincroniza y recuperación tras una actualización fallida.
- Desinstalación que conserve las partidas y copias.
- Navegación de Decky con mando, textos en castellano e inglés y temas claro y oscuro.
- Exportación de diagnóstico sin credenciales.

## 13. Pendientes explícitos al iniciar el proyecto

Estas cuestiones no tienen una solución técnica cerrada en la conversación:

- Mecanismo de interceptación del lanzamiento en Gaming Mode.
- Lenguajes, frameworks, empaquetado y comunicación entre componentes.
- Forma de aprendizaje y validación de nuevas rutas de partidas.
- Identificación común de un mismo juego y sus partidas entre equipos.
- Metadatos de sincronización y criterio de detección y resolución de conflictos.
- Retención del historial, tratamiento de borrados y límites de almacenamiento.
- Flujo de autenticación de OneDrive y protección de credenciales del NAS; Google Drive queda aplazado.
- Mecanismo concreto de actualizaciones, verificación del paquete y recuperación.
- Convivencia con otros sincronizadores, incluido Steam Cloud, para evitar escrituras concurrentes.
- Flujo y alcance de la migración entre proveedores.
- Licencia del proyecto y requisitos de distribución de dependencias.
- Archivos gráficos finales, tipografía y mockups definitivos.

Resolverlas con evidencia y documentar las decisiones. No convertir supuestos en promesas al usuario.
