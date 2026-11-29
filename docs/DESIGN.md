# Diseño propuesto

El propietario ha aprobado el logo de órbita con flechas. El documento conserva la propuesta visual como referencia. Tras el «go» existe una primera interfaz QML; la imagen conceptual no debe confundirse con una captura del programa.

[Propuesta visual: temas oscuro y claro](../assets/mockups/phase-1-design-proposal.png).

## Identidad

- Nombre: **SaveOrbit**, con «Orbit» destacado cuando el contraste lo permita.
- Eslogan exacto: **Play anywhere. Continue everywhere.**
- Logo fuente: [SVG recuperado y aprobado](../assets/branding/logo-reference.svg). No es un archivo original PNG ni una colección de variantes ya terminadas.
- Marca: cian `#00CDEB`, azul `#087DF5`, violeta `#692DE8`; órbita `#00BDEB`.
- Tipografía propuesta: Noto Sans, pendiente de comprobar licencia y empaquetado.
- Estilo: minimalista y futurista, con superficies simples y acentos contenidos.

Preparar posteriormente iconos de aplicación de 48–512 px y favicon de 16/32 px. Mantener proporciones, margen y silueta del logo. Comprobar flechas y órbita a tamaños pequeños antes de decidir si requieren una simplificación óptica. No se han exportado ni validado esas variantes.

## Sistema visual propuesto

| Elemento | Oscuro | Claro |
| --- | --- | --- |
| Fondo | `#0B1020` | `#F3F6FC` |
| Superficie | `#151E32` | `#FFFFFF` |
| Texto principal | `#F4F7FF` | `#111A2E` |
| Texto secundario | `#B8C4D9` | `#46546B` |
| Foco | Cian con borde y cambio de superficie | Azul profundo con borde y cambio de superficie |

Medidas de partida a 1280×800: márgenes exteriores de 32 px, separación de 16–24 px, cuerpo de 22 px, títulos de 32 px y controles de 56–64 px de alto. Son parámetros de diseño pendientes de comprobar en consola. Evitar usar el cian de marca como texto pequeño sobre blanco. Objetivo de contraste: 4,5:1 en texto normal y 3:1 en componentes/foco.

## Pantallas de fase 1

| Pantalla | Contenido y acción principal |
| --- | --- |
| Inicio / Mis juegos | Logo, lista descubierta, estado por instalación y «Buscar partidas». Sin estadísticas inventadas. |
| Añadir o buscar juego | Nombre, candidatos Ludusavi y confirmación; muestra contexto de instalación/prefijo. |
| Confirmar coincidencia | Candidatos distinguibles y opción de búsqueda manual; no preconfirmar un resultado aproximado. |
| Detalle del juego | Nombre local, título de catálogo, tipo de vinculación, fecha del escaneo y resultado. |
| Archivos encontrados | Lista desplazable con rutas legibles, tamaños y advertencias; no ofrece restaurar o borrar. |
| Corregir búsqueda | Cambiar vinculación, indicar prefijo/raíz o registrar carpeta manual. Selector grande navegable con mando. |
| Configuración | Idioma, tema, raíces adicionales, estado del catálogo y diagnóstico. |

Propuesta de distribución: cabecera de marca; navegación lateral breve; listado central; detalle de la selección; barra inferior persistente de controles. En pantallas estrechas, abrir el detalle como una pantalla propia para no reducir el tamaño de los controles. No depender de hover ni de un menú contextual de ratón.

## Mando y texto

- Cruceta/stick: mover foco; A: activar/aceptar; B: volver/cerrar; X: buscar/actualizar cuando esté disponible. Mostrar las acciones según el contexto y la asignación efectiva.
- Orden de foco determinista; conservar selección al volver; desplazar la lista para mantener el foco visible.
- No dejar el foco atrapado ni moverlo por la llegada de resultados. Las ventanas modales reciben foco y lo devuelven al control de origen.
- Pulsar un campo debe permitir introducir texto sin teclado físico. Validar teclado de Steam; si no está disponible, ofrecer un teclado integrado utilizable con mando. No dar por resuelto este requisito por abrir una caja de texto.
- Confirmaciones y elección de rutas también deben ser accesibles con mando. No delegar una función imprescindible en un selector de archivos que solo funcione con ratón.

## Estados y lenguaje

«Sin juegos» → «Buscando juegos» → «Sin vincular / Confirmar coincidencia / Vinculado» → «Buscando partidas» → «Partidas encontradas / Sin archivos encontrados / Búsqueda incompleta / Error».

Cada estado debe incluir texto, no solo color. Mostrar acción de recuperación cuando proceda. Un error de lectura no se presenta como ausencia de partidas. Mostrar «Solo detección: no modifica tus partidas» en fase 1. No utilizar «Todo sincronizado», versiones ficticias ni proveedores conectados.

La propuesta visual generada en la conversación contiene datos ilustrativos y no es una captura de una aplicación funcional. Sus representaciones de marca no sustituyen el SVG aprobado. No acredita mando, legibilidad, contraste o compatibilidad reales.
