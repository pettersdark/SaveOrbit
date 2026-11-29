# Seguridad y límites

Reglas aplicables al primer incremento y a fases futuras. La detección, aislamiento de configuración y validación de paquetes tienen implementación y pruebas; las garantías sobre sincronización/restauración todavía no existen.

## Fase 1

- Leer partidas y metadatos sin alterarlos. Solo SaveOrbit puede guardar su propia configuración, catálogo aislado, asociaciones y diagnósticos locales necesarios.
- No modificar configuración de Steam, registro Wine ni configuración personal de Ludusavi. No recorrer todo el sistema para sustituir la falta de contexto de instalación.
- Mantener operaciones dentro de raíces seleccionadas/descubiertas; comprobar enlaces simbólicos y permisos. No seguir rutas inesperadas con una futura autorización de escritura implícita.
- La detección ordinaria funciona como usuario. Mostrar errores de acceso; no elevar toda la aplicación ni solicitar contraseña para ocultar una mala resolución de rutas.
- Consultar Ludusavi sin comandos de copia/restauración real ni sincronización implícita. Comprobar su comportamiento con configuración aislada.
- No ejecutar nombres de juegos o rutas como texto de shell. Validar salidas, tiempos de espera, cancelación y respuestas parciales.
- Descargar herramientas/catálogos mediante conexiones verificadas y comprobar procedencia e integridad según el mecanismo oficial disponible. No desactivar TLS, firmas o checksums.
- No telemetría. La actualización del catálogo y las descargas necesarias son conexiones explícitas con su propósito indicado. Sin catálogo local no hay detección de catálogo sin una primera descarga.
- No exportar logs automáticamente. Mostrar y depurar el diagnóstico: rutas pueden contener nombres de usuario y otros datos privados.

## Fases con escritura

Antes de restaurar, conservar una copia recuperable del estado actual. Validar hashes y preparación, coordinar operaciones y excluir juegos activos. Probar fallos a mitad de operación. Conservar versiones divergentes; no decidir conflictos únicamente por fecha.

No borrar historial ni partidas sin política documentada y acción explícita aplicable. Desinstalar conserva los datos del usuario. Guardar credenciales de OneDrive/NAS mediante mecanismos apropiados del sistema, sin incluirlas en código, logs o exportaciones.

Polkit es una opción para acciones concretas que realmente necesiten privilegios. Debe validarse su agente de autenticación en Gaming Mode y ofrecer una explicación de la acción. Añadir SaveOrbit a Steam no concede privilegios. No pedir permisos de administrador como parte rutinaria del escaneo.

La restauración previa al lanzamiento, el empaquetado seguro y el actualizador requieren validación específica. No son capacidades garantizadas por esta documentación.

## Actualizaciones de la aplicación

Implementadas desde fase 1 por petición del propietario. HTTPS verificado y SHA-256 de GitHub, comprobación de tamaño y contenido, extracción sin enlaces ni rutas de escape, arranque aislado y activación por enlace atómico. Conservar la versión anterior y no limpiar datos automáticamente. La búsqueda al iniciar se puede desactivar; instalar automáticamente requiere activar su opción. Los metadatos o paquetes sin verificación se rechazan. Cerrar juegos antes de actualizar. No se afirma detección universal de juegos activos ni coordinación con un motor de sincronización inexistente.
