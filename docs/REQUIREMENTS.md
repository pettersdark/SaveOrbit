# Requisitos

Estado: implementación autorizada por el propietario. Requisitos de la primera prueba; las verificaciones y límites se registran en TEST_PLAN.md.

## Fase 1: encontrar partidas

El usuario instala juegos, incluidos juegos externos añadidos manualmente a Steam, y SaveOrbit utiliza su nombre para intentar vincularlos con Ludusavi. No debe exigir conocer la carpeta de las partidas.

| ID | Requisito | Criterio de aceptación previsto |
| --- | --- | --- |
| F1-01 | Aplicación completa desde Steam | Se abre como juego externo en Big Picture / Gaming Mode y también desde escritorio. |
| F1-02 | Descubrimiento de juegos | Lee instalaciones Steam y accesos externos sin modificar su configuración. Permite añadir un juego manualmente si no se descubre. |
| F1-03 | Vinculación automática | Usa el nombre del acceso/juego y una coincidencia inequívoca del catálogo. Si existe un identificador fiable, lo usa como evidencia adicional. No trata el ID de un acceso externo como un ID de tienda. |
| F1-04 | Coincidencias ambiguas | Muestra candidatos y solicita selección; una similitud aproximada no basta para vincular automáticamente. |
| F1-05 | Vinculación manual | Permite buscar otra entrada de Ludusavi, confirmarla y corregir una asociación anterior. |
| F1-06 | Persistencia | Recuerda la asociación por instalación, incluso entre reinicios; dos instalaciones con el mismo nombre pueden tener prefijos distintos. |
| F1-07 | Búsqueda local | Utiliza las reglas de Ludusavi con el contexto real de usuario, instalación, unidad y prefijo Wine/Proton. |
| F1-08 | Resultados reales | Distingue catálogo reconocido, búsqueda pendiente, archivos encontrados, ausencia de archivos y búsqueda incompleta/error. Muestra rutas y recuentos procedentes del escaneo. |
| F1-09 | Corrección de contexto | Permite indicar la instalación, raíz adicional o prefijo. Un prefijo Wine debe identificarse como tal, sin asumir que toda la instalación es el prefijo. |
| F1-10 | Sin entrada de catálogo | Permite registrar una carpeta manual como ubicación aportada por el usuario, sin presentarla como detección de Ludusavi. No aprende otras rutas automáticamente. |
| F1-11 | Mando | Lista, búsqueda, selección, confirmación, rutas y ajustes accesibles sin ratón; entrada de texto mediante teclado en pantalla. |
| F1-12 | Solo lectura de partidas | Buscar, cancelar o fallar no modifica partidas, registro Wine, configuración Steam ni archivos de otros programas. |
| F1-13 | Sin conexión | Con catálogo previamente disponible permite búsqueda local; sin catálogo muestra el requisito de descarga, sin inventar resultados. |
| F1-14 | Presentación | Español e inglés, claro/oscuro, foco visible y funcionamiento previsto a 1280×800 y 1280×720. |

Las unidades secundarias y microSD forman parte de las pruebas previstas. Proton oficial, GE y CachyOS son objetivos de compatibilidad; cada variante debe validarse antes de anunciar soporte.

## Requisitos añadidos al dar el «go»

- **F1-15:** descarga inicial desde GitHub, paquete autónomo e instalación de usuario sin sudo; acceso estable añadible a Steam.
- **F1-16:** página de actualizaciones integrada, búsqueda al iniciar y opción de instalación automática; verificar integridad, probar arranque, conservar configuración y permitir recuperación. El primer canal incluye prereleases.
- **F1-17:** español e inglés en toda la interfaz y en las instrucciones de instalación.

## Flujo principal

Abrir → descubrir/añadir juego → intentar asociación → confirmar si es ambigua → buscar con el contexto de instalación → mostrar archivos o explicar el impedimento → corregir asociación/prefijo si hace falta → repetir.

«Reconocido en Ludusavi» no equivale a «partidas encontradas». Un archivo encontrado tampoco prueba que el juego lo pueda cargar ni que represente todo su progreso.

## Límites de la primera entrega

No incluye copia, restauración, sincronización, borrados, vigilancia de juegos, interceptación de lanzamiento ni Decky. Las actualizaciones integradas de la propia aplicación sí forman parte de fase 1 por petición posterior del propietario. La prueba de recuperación solicitada previamente se conserva como siguiente hito de seguridad antes de la sincronización. No se descarta, pero no se incluye en el primer entregable de detección.

Los detalles de reconocimiento de instalaciones se comprobarán contra formatos reales. Un error de permisos se muestra como error; no se convierte en «no hay partidas» ni se resuelve elevando toda la aplicación.
