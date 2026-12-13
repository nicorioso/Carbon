# Wallpapers Carbon v1

**Carbon Plane es el wallpaper oficial aprobado para Carbon v1.** La aprobación corresponde al diseño. CARBON-007-B.2 prepara su integración con Hyprpaper en staging. El fondo de la sesión sigue siendo el anterior.

## Origen y recursos seleccionados

Plane es una composición vectorial original de planos oblicuos, con peso hacia el tercio inferior derecho y una cuña de equilibrio a la izquierda. Usa el fondo `#121212`, superficies próximas a `#1b1b1b` y aristas discretas. La fuente no requiere fuentes tipográficas, imágenes ni otros recursos externos.

El estudio B.1 comparó Plane, Grid y Horizon. El historial de diseño y sus láminas están en `feature/carbon-007-wallpaper-design` en el commit `cdef2a6`. La integración conserva el material de Plane útil para escritorio y las referencias de Wofi y Focus.

| Recurso | Archivo a 1920 × 1080 |
|---|---|
| Fuente original | [wallpaper.svg](../assets/wallpapers/carbon-v1/plane/wallpaper.svg) |
| PNG oficial | [wallpaper.png](../assets/wallpapers/carbon-v1/plane/wallpaper.png) |
| Waybar Segmented | [Mockup de escritorio](../assets/wallpapers/carbon-v1/plane/previews/desktop-mockup.png) |
| Hyprlock Carbon Focus | [Mockup de bloqueo](../assets/wallpapers/carbon-v1/plane/previews/lockscreen-mockup.png) |
| Wofi Segmented | [Mockup de lanzador](../assets/wallpapers/carbon-v1/plane/previews/wofi-mockup.png) |

La exportación aprobada coincide byte a byte con `rsvg-convert` 2.63.4 a tamaño nativo. El PNG versionado es la entrada de instalación. Esto permite publicar el recurso sin depender del renderizador ni de una ruta al checkout. [Preparación en staging y rollback](HYPRPAPER.md)

## Compatibilidad visual

La franja superior del 12 % queda uniforme detrás de la barra. El campo central, del 30 % al 70 % de ancho y del 25 % al 63 % de altura, mantiene una base oscura para reloj y diálogos. Las aristas dan carácter al fondo cuando el escritorio está despejado y quedan en la periferia de los controles de Wofi. Carbon Focus conserva su fondo plano. Su mockup sirve para valorar una posible adaptación futura.

A 1920 × 1080 se espera cobertura completa en `eDP-1` a escala 1. A 1366 × 768 el recorte centrado quita menos de un píxel vertical de la fuente en total. A 1024 × 600 quita 38,4 px por lado y conserva el centro oscuro. Ambas previsiones se revisaron en las láminas estáticas de B.1. El escalado fraccional puede suavizar las aristas de 1 px. Conviene revisar cuánto plano inferior queda visible en salidas verticales o ultrapanorámicas. Los mockups y los recortes de B.1 son evaluaciones estáticas. La comprobación en sesión queda pendiente de autorización.
