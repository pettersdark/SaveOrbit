# Plan por fases

## Situación actual: primer incremento

El propietario ha autorizado implementar la fase 1 y añadido actualizaciones integradas desde la primera entrega. Ya existe el primer incremento de aplicación; publicación, empaquetado y validación se registran por separado. No declarar una release publicada hasta verificarlo.

## Fase 1 — encontrar partidas localmente

Orden de validación de la primera entrega:

1. Fijar versiones y comprobar CLI/esquemas de Ludusavi; explorar Qt, foco, Gamescope y teclado.
2. Construir el núcleo de descubrimiento de instalaciones y vinculación inequívoca/manual, con datos de prueba aislados.
3. Integrar búsqueda de partidas con contexto de prefijo/unidad y estados completos de error/cancelación.
4. Desarrollar la aplicación visual con mando, dos idiomas y temas claro/oscuro desde esta fase.
5. Preparar paquete preliminar e instrucciones para añadirlo a Steam. Validar integridad y dependencias del paquete.
6. Entregar una prerelease descargable de GitHub para pruebas del propietario. Registrar evidencia por juego y plataforma antes de afirmar compatibilidad.

Salida de fase: el usuario puede encontrar sus juegos y sus archivos o corregir el contexto sin conocer inicialmente las carpetas, con navegación por mando y sin modificar partidas. Los escenarios y resultados se registrarán en el [plan de pruebas](TEST_PLAN.md).

## Fase 2 — OneDrive y NAS/SMB

Primero validar copia local verificada, restauración con copia previa y recuperación tras interrupciones. Esto conserva la prueba de recuperar partidas solicitada al principio, sin mezclar escrituras con el primer escáner.

Después integrar Rclone, autenticación y proveedores OneDrive/NAS; colas sin conexión, conflictos conservando ambas versiones e historial. Definir borrados, retención, metadatos, protección de credenciales y convivencia con Steam Cloud antes de habilitar automatizaciones. No ejecutar un espejo destructivo como política de sincronización implícita.

Google Drive está aplazado y no forma parte de los dos proveedores prioritarios actuales.

## Fase 3 — Decky

Acceso rápido y notificaciones, apoyados en el mismo núcleo. Resolver coordinación entre interfaces. Interceptación del lanzamiento y restauración automática solo después de demostrar que terminan antes de que el juego lea partidas; detectar un proceso ya arrancado no basta.

## Decisiones que siguen abiertas

Validación del diseño en dispositivos, reconocimiento de instalaciones de lanzadores fuera de Steam, mapeos específicos de mando y permisos puntuales bajo Gamescope. El primer incremento fija dependencias, paquete onedir, licencia MIT y teclado integrado; su funcionamiento real en consola sigue pendiente. Resolver las necesarias para fase 1 mediante pruebas técnicas al comenzar. Las decisiones exclusivas de sincronización no bloquean preparar el detector.

Instalador gráfico completo y otras capacidades finales se abordarán según dependencias. La instalación de usuario, las actualizaciones integradas y la recuperación de versión anterior sí forman parte del primer incremento autorizado.
