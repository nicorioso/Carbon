# CARBON-007-A.1 — Hyprlock y fondos Carbon

## Punto de partida

La auditoría se registró por separado en `dc6b44f`, a partir de `main` en `3e94791`. La sesión usa el mismo JPEG privado para escritorio, bloqueo y login, con copias independientes en SDDM. Hyprpaper declara una asignación fija por monitor. Hyprlock se invoca desde `Super + L` y Hypridle y conserva un campo cuadrado con PAM. Se propone cambiar su composición y la gestión de recursos, manteniendo las rutas de arranque y autenticación. [Auditoría de sesión](SESSION-EXPERIENCE-AUDIT.md)

## Dos conceptos de bloqueo

| | Carbon Focus | Carbon Identity |
| --- | --- | --- |
| Composición | Reloj de tamaño 100 en un eje central, fecha debajo y campo a 91 unidades bajo el centro. | Reloj de tamaño 64 y fecha en la columna izquierda. Panel de 372 × 300 a la derecha, con avatar neutro, usuario y campo. |
| Identidad | Omite avatar y nombre. Favorece una lectura rápida y reduce información visible en la pantalla bloqueada. | Monograma geométrico cuadrado y nombre nativo mediante `$USER`. El HTML muestra una cuenta ficticia. Una foto sería una opción de perfil futuro. |
| Elementos compartidos | Fondo plano Carbon, fecha secundaria, campo de 312 × 52, radio 0 y contraste alto. | La misma paleta y lógica de entrada, con jerarquía y balance asimétricos. |
| Geometría a revisar | Escalas y pantallas muy bajas. | Pantallas estrechas y nombres largos. Los offsets nativos son fijos y las columnas no se apilan automáticamente. |

**Recomendación visual.** Focus como candidato principal. Su eje vertical conserva la jerarquía en más geometrías y omite datos de cuenta. Identity ofrece una alternativa deliberadamente distinta si el usuario desea que el bloqueo identifique el perfil.

Los prototipos se generan como `preview.html` para cada variante. Funcionan localmente con HTML, CSS y JavaScript incluidos. Sus controles ofrecen cinco estados, incluidos campo enfocado, escritura, rechazo y verificación, dos formatos de fecha y hora y lienzos lógicos de **1920 × 1080** y **1024 × 600**. El HTML usa texto ficticio, no contiene formulario ni campo donde teclear una contraseña y no usa recursos externos.

## Compatibilidad y estados nativos

En Hyprlock **0.9.7** se verificaron en el código de la versión los bloques `background`, `shape`, `label` e `input-field`, sus propiedades y la sustitución de `$TIME`, `$USER` y `$PAMFAIL`. El reloj usa la expansión nativa. La fecha emplea el formato compacto `%d/%m/%Y` mediante `cmd[update:60000] date`. Es la única llamada externa de los candidatos, con un comando fijo de coreutils y actualización cada minuto. La hora con segundos y la fecha extensa son escenarios visuales del prototipo. [Campos de configuración de Hyprlock 0.9.7](https://github.com/hyprwm/hyprlock/blob/v0.9.7/src/config/ConfigManager.cpp) · [Formato de etiquetas](https://github.com/hyprwm/hyprlock/blob/v0.9.7/src/renderer/widgets/IWidget.cpp)

El fondo usa `path =` vacío, un color Carbon y cero pasadas de blur. Las etiquetas y el campo usan Noto Sans, y el HTML toma la misma familia del motor. Las posiciones de Hyprlock están centradas por monitor con offsets declarados. En Identity, las shapes y el monograma representan el avatar sin usar imágenes. La definición de tipografía, tamaño y foco en HTML aproxima la composición. El render nativo puede variar por escala, fuentes y reglas del locker. [Widgets y posicionamiento](https://wiki.hypr.land/hypr-ecosystem/user/hyprlock/)

| Estado | Hyprlock nativo | Qué muestra el HTML |
| --- | --- | --- |
| Listo | Campo visible tras borrar su contenido. Placeholder «Contraseña» y contorno `#a0a0a0` sobre `#1b1b1b`. | Mismo campo con placeholder. |
| Enfoque y escritura | El locker recibe el teclado y representa la entrada mediante sus indicadores. El campo nativo conserva su contorno base. | El selector simula un contorno más claro y puntos ficticios. El contorno de foco separado pertenece al prototipo. |
| Comprobación | `check_color` usa `#d6d6d6`. `check_text` configura «Verificando…» para la presentación que permita el estado interno de Hyprlock. | Texto y contorno de verificación. |
| Fallo | `fail_color=#f5f5f5` y texto de acceso rechazado con `$PAMFAIL`. | Mensaje ficticio con contorno claro. |

Los estados llevan texto además de variaciones monocromáticas de borde. El contraste nominal del texto principal sobre el fondo plano es de 17,18:1, y el del contorno de la entrada sobre su superficie es superior a 3:1. Son pares de tokens, no mediciones del render nativo. No se cambian el módulo PAM, las señales de autenticación, el cursor oculto, Wayland, Hypridle ni los atajos. [Implementación del campo de contraseña](https://github.com/hyprwm/hyprlock/blob/v0.9.7/src/renderer/widgets/PasswordInputField.cpp)

## Fondos portables

| Opción | Ventaja | Coste |
| --- | --- | --- |
| A · Imagen compartida | Una fuente visual y menos recursos por mantener. Los encuadres y opacidades pueden variar por componente. | Requiere elegir un original que funcione en varias proporciones y reservar contraste para reloj y formulario. |
| B · Familia relacionada | Permite ajustar encuadres y peso visual a cada superficie manteniendo parentesco. | Exige aprobar versiones, variantes y recursos adicionales. |
| C · Imagen por componente | Ofrece máximo control y personalización por perfil. | Facilita la divergencia y aumenta la cantidad de rutas y respaldos. |

**Recomendación para v1.** Empezar por **A**, con un recurso oficial común que se apruebe más adelante y variaciones de encuadre. Mantener un fallback neutro local y permitir que un perfil de equipo futuro seleccione un fondo o un monitor específico. Los candidatos de esta fase usan una superficie plana en Hyprlock y un **PNG técnico de 16 × 16** derivado de `background` para Hyprpaper. Son referencias de contraste y recuperación. El JPEG privado actual queda intacto.

Para una futura instalación se recomienda una carpeta de recursos en `$XDG_DATA_HOME/carbon/wallpapers`, con alternativa `~/.local/share/carbon/wallpapers` cuando XDG no esté definido. El instalador futuro resolvería y comprobaría las rutas en la máquina local, incluidas existencia, lectura, formato y confinamiento del destino. Las preferencias por monitor y los archivos personales quedarían en el perfil del equipo. Cuando un fondo opcional falte, se conservaría el recurso neutral ya verificado. Si también falta el fallback, se debe detener la preparación. Un hash puede identificar un recurso compartido sin incluir su contenido en el perfil.

### Hyprpaper 0.8.5

El candidato base usa `monitor = *`, `fit_mode = cover`, IPC activo y splash desactivado. El ejemplo adicional conserva el comodín y añade `DP-1` y `HDMI-A-1` como conectores ficticios con ajustes explícitos. La biblioteca Hyprlang instalada devuelve el comodín y ambos identificadores al analizar la configuración. El matcher de **0.8.5** busca primero una asignación explícita y después el comodín. En esa versión el comentario de implementación prefiere `*` frente al monitor vacío, porque Hyprlang puede omitir la clave vacía. El cargador descarta asignaciones con una ruta que no existe. El fallback depende de que su propio PNG sea válido y siga disponible. [Matcher de Hyprpaper 0.8.5](https://github.com/hyprwm/hyprpaper/blob/v0.8.5/src/config/WallpaperMatcher.cpp) · [Carga de rutas](https://github.com/hyprwm/hyprpaper/blob/v0.8.5/src/config/ConfigManager.cpp)

Los paths del bundle son relativos al **directorio de trabajo del proceso** para wallpapers en 0.8.5. El candidato de revisión queda autocontenido en su staging. Una instalación futura debe traducirlos a rutas absolutas canónicas comprobadas, derivadas de XDG y libres de nombres personales incrustados en las plantillas. Se mantiene la unidad systemd de usuario y la asignación efectiva durante esta fase.

### Preparación para SDDM

La dirección visual y un recurso compartido aprobado pueden reutilizarse. El greeter necesita su propia copia legible del fondo dentro del tema, con una referencia relativa e independiente del HOME del usuario. El monograma o el modelo de usuarios del greeter puede sustituir la comparación literal con una cuenta local. Un avatar real requiere una elección expresa y un fallback neutro. SDDM conserva por separado QML, recursos, selección, validación de pantalla de acceso y recuperación desde TTY. Esta etapa no genera QML ni prepara su activación. [Dependencias y recuperación de SDDM](SESSION-EXPERIENCE-AUDIT.md#sddm)

## Generación en staging

El generador actual usa los tokens y publica cada bundle en una operación de directorio. `theme.json` sigue siendo la única fuente de colores. Cada variante de Hyprlock genera su configuración y un HTML a partir de las plantillas compartidas. El destino Hyprpaper publica el PNG técnico junto con los dos ejemplos de configuración. No se depende de que una imagen ya exista en el escritorio activo.

```bash
stage=$(mktemp -d /tmp/carbon-session.XXXXXXXX)
for variant in focus identity wallpaper; do
    python -B dotfiles/.config/carbon/scripts/generate-theme.py \
        --input dotfiles/.config/carbon/theme.json \
        --target "session-$variant" --output "$stage/$variant"
done
brave "$stage/focus/preview.html" "$stage/identity/preview.html"
```

| Bundle | Archivos |
| --- | --- |
| `focus/` | `hyprlock.conf`, `preview.html` |
| `identity/` | `hyprlock.conf`, `preview.html` |
| `wallpaper/` | `hyprpaper.conf`, `hyprpaper-multimonitor.example.conf`, `carbon-fallback.png` |

## Pruebas y límites

`python -B tests/session-design/test_session_design.py -v` ejecuta ocho comprobaciones. Usa el analizador Hyprlang instalado con el subconjunto de propiedades generadas. Comprueba sintaxis y bloques, el comodín y los monitores de ejemplo, publicación determinista, ausencia del PNG, tokens, HTML autocontenido, rutas portables y rechazo de destinos XDG activos o accesos por enlaces. La detección del PNG ausente se prueba retirando una copia dentro de un directorio temporal. Un bundle incompleto se rechaza y requiere un destino de revisión nuevo.

Brave en modo headless y sin red comprobó **40 combinaciones** de variante, estado, longitud de fecha/hora y dimensiones, y produjo seis capturas de los prototipos. También pasaron las 94 pruebas de Carbon, las cinco comprobaciones causales de GTK 4 y su matriz Wayland aislada. Se comprobaron por lectura las configuraciones activas y versionadas, el atajo `Super + L`, Hypridle, los hashes protegidos y las copias SDDM. Hyprlock no se ejecutó. El parser aislado no certifica la composición, el bloqueo real, PAM ni el render de Hyprpaper y SDDM.

La prueba nativa futura debe cubrir fuentes, geometría a escala 1 y fraccional, pantallas estrechas y externas, contraseña vacía e incorrecta, autenticación en curso, bloqueo manual y automático y reanudación. Las pruebas de sesión deben usar un contexto autorizado y un acceso alternativo. Nombres largos y detalles de Pango o escalado pueden requerir ajuste de Identity. Un PNG válido también requiere resolver bien su ruta al instalar.

## Instalación y rollback futuros

1. Elegir y aprobar una variante de Hyprlock y un perfil de fondos. Generarlos en staging. Resolver el fallback y cualquier imagen opcional a partir del directorio de recursos comprobado.
2. Respaldar por separado configuraciones nativas y todos los archivos que referencian, con hashes, permisos y metadatos. Comprobar que las rutas originales siguen coincidiendo con la línea base y que un TTY autorizado permanece disponible.
3. Tras una autorización de despliegue, publicar primero recursos verificados y después cada configuración como operación de archivo atómica. Validar Hyprpaper y Hyprlock en tandas separadas, con autorización independiente para aplicar fondos o probar el bloqueo. Conservar las unidades y el cableado existente.
4. Para recuperar, restituir los recursos previos y sus configuraciones desde los respaldos comprobados. Verificar rutas y hashes antes de una nueva lectura por Hyprpaper o de lanzar Hyprlock en una sesión de prueba. El ensayo de SDDM lleva su propio respaldo del árbol de sistema y la comprobación previa de acceso desde TTY.

## Decisiones pendientes

- Elegir **Focus** o **Identity** y confirmar el tratamiento de la identidad en pantalla de bloqueo.
- Aprobar la dirección del futuro wallpaper oficial. Decidir si el JPEG actual seguirá disponible como opción privada.
- Confirmar los tamaños y escalas que debe cubrir el diseño antes de una prueba nativa.
