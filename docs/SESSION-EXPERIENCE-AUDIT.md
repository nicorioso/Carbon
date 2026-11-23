# CARBON-007-A.0 — Auditoría de Hyprlock, Hyprpaper y SDDM

## Resumen ejecutivo

La sesión usa un **mismo JPEG oscuro** para el escritorio, el bloqueo y el inicio de sesión. Hyprpaper lo muestra en `eDP-1`, Hyprlock lo oscurece y desenfoca, y SDDM desenfoca una copia local al tema y superpone negro. Hyprlock y Hyprpaper dependen de rutas absolutas del HOME. SDDM funciona con recursos relativos a su tema de sistema, pero vincula el avatar a un nombre de cuenta mediante una condición literal.

La base ya comparte tipografía, superficies oscuras y bordes cuadrados con Carbon. Las mayores oportunidades visuales son reducir la dependencia del avatar y del desenfoque en las pantallas de acceso, organizar mejor reloj y formulario y diferenciar sus estados. Conviene conservar los mecanismos de bloqueo, autenticación y selección de sesión. SDDM debe tratarse como un despliegue independiente y posterior, con recuperación desde TTY preparada.

## Entorno y método

| Elemento | Estado verificado |
| --- | --- |
| Git | `main` en `3e94791`, limpio al inicio. El único archivo añadido durante la auditoría es este informe. |
| Sesión | Hyprland 0.57.2, Wayland, sesión local activa iniciada por SDDM. Cadena observada `sddm-helper → start-hyprland → Hyprland`. |
| Pantalla | `eDP-1`, 1920 × 1080, escala 1. Única salida activa observada. |
| Paquetes | Hyprlock 0.9.7-3, Hyprpaper 0.8.5-4, Hypridle 0.1.8-2, SDDM 0.21.0-7 y systemd 262.2-1. El tema Carbon declara Qt 6. El equipo tiene Qt Base 6.12.0-5, `qt6-declarative` 6.12.0-4 y `qt6-5compat` 6.12.0-1. |
| Evidencia | Consulta de unidades, IPC de lectura, archivos y journal acotado del arranque. Comparaciones de archivos y análisis agregado de la imagen de fondo. |
| Alcance visual | Hyprpaper se verificó en vivo por IPC. Para Hyprlock se reconstruyó la configuración que seleccionan las invocaciones. Para SDDM se verificaron el tema del arranque y su QML. Las pantallas de bloqueo y login no se volvieron a abrir. |

Se usaron las siguientes categorías para Hyprlock. **A** identifica lógica funcional que se debe preservar, **B** indica aspectos visuales rediseñables, **C** marca dependencias del equipo o usuario, y **D** señala cambios con riesgo de interrumpir el bloqueo o el acceso.

## Hyprlock

### Configuración efectiva e integración

La ruta seleccionada por las invocaciones normales es `~/.config/hypr/hyprlock.conf`. El atajo `Super + L` llama `hyprlock` directamente desde `hyprland.lua`. Hypridle también lo invoca sin `--config`, con comprobaciones previas mediante `pidof` o `pgrep`. El archivo de usuario existe, no declara `source` y coincide byte a byte con Git y el respaldo privado. La resolución de ruta se basa en las invocaciones y el entorno observado. No había un proceso Hyprlock activo en el momento de la auditoría. El archivo de ejemplo de proveedor y el `.bak` difieren en su función. [Configuración y búsqueda de archivos de Hyprlock](https://wiki.hypr.land/hypr-ecosystem/user/hyprlock/)

`hypridle.service` está habilitada y activa mediante `graphical-session.target`, condicionada a `WAYLAND_DISPLAY` y sin drop-ins. La unidad ejecuta `/usr/bin/hypridle`, y su journal identifica `~/.config/hypr/hypridle.conf`. Los tiempos están declarados en ese archivo y no se probaron de forma activa.

| Flujo | Comportamiento declarado | Clase |
| --- | --- | --- |
| Bloqueo manual | `Super + L` ejecuta `hyprlock`. La ruta directa carece de la comprobación de instancia que usa Hypridle. | A, D |
| Bloqueo solicitado e inactividad | `lock_cmd` comprueba si Hyprlock está abierto. A los 300 s se usa `pgrep -x hyprlock` antes de iniciar otra instancia. | A, D |
| Suspensión y reanudación | Antes de dormir se comprueba y lanza Hyprlock. A los 420 s se apaga DPMS y el retorno de actividad lo enciende. A los 900 s Hypridle solicita suspensión. `after_sleep_cmd` también enciende DPMS al volver de la suspensión. | A, D |
| Autenticación | Hyprlock usa el módulo PAM predeterminado `hyprlock`. `/etc/pam.d/hyprlock` incluye `login` para autenticación. El archivo visual no declara un backend alternativo. | A, D |

### Diseño declarado

Todos los widgets dejan `monitor` vacío, por lo que se dirigen a las salidas disponibles. La tabla usa offsets crudos `(x, y)` respecto de la alineación horizontal y vertical al centro. Noto Sans Regular está disponible según Fontconfig.

| Elemento | Valor en `hyprlock.conf` | Clase y decisión |
| --- | --- | --- |
| Fondo | JPEG personal compartido con Hyprpaper. `blur_passes=3`, `blur_size=8`, `brightness=0.55`. El archivo indica una imagen estática, sin captura de pantalla ni overlay independiente. | B, C, D. Probar contraste con distintos fondos y una alternativa de color plano. |
| Avatar | JPEG personal, tamaño 144, radio 0, borde de 2 en `#d6d6d6`, posición `(0, 82)`. | B, C. Puede convertirse en un recurso opcional. |
| Reloj | `$TIME`, Noto Sans, tamaño 38, `#f5f5f5`, posición `(0, 200)`. No se declara una etiqueta de fecha. | B. Conservar la lectura rápida y revisar la jerarquía. |
| Identidad | `$USER`, Noto Sans, tamaño 22, `#f5f5f5`, posición `(0, -24)`. Revela el nombre local en el bloqueo. | B, C. Decidir si la identidad debe mostrarse. |
| Contraseña | 340 × 52, posición `(0, -82)`, radio 0 y contorno de 2. Fondo `#1b1b1b`, texto `#f5f5f5`, borde `#d6d6d6`, placeholder «Contraseña». El campo permanece visible cuando está vacío. | A, B, D. Mantener una entrada visible y utilizable. |
| Estados | Verificación `#a0a0a0`, fallo `#f5f5f5`, texto de fallo `$PAMFAIL`. Cursor oculto. Los indicadores y animaciones sin ajuste explícito dependen de la versión instalada. | A, B, D. Conservar la información de error y un estado verificable con teclado. |

## Hyprpaper

| Parámetro | Resultado y origen | Portabilidad e implicación |
| --- | --- | --- |
| Configuración | `~/.config/hypr/hyprpaper.conf`, unidad con `ExecStart=/usr/bin/hyprpaper`, sin argumento de configuración ni drop-ins. El proceso usa `wayland-1` y las rutas XDG predeterminadas. | La ruta nativa es reproducible. |
| Fondo efectivo | `hyprctl hyprpaper listactive` confirmó `eDP-1` con el JPEG de 1920 × 1200 bajo el HOME. Es la única asignación declarada. | Ruta absoluta dependiente de la cuenta y salida fija dependiente del hardware. |
| Ajuste | `fit_mode=cover`; llena la salida manteniendo la proporción y puede recortar la imagen. En el panel 1920 × 1080 el origen tiene excedente vertical. | Revisar el punto de interés y portátiles con otra relación de aspecto. |
| Inicio | `hyprpaper.service` habilitada, activa, con `PartOf`, `Requires` y `After` respecto a `graphical-session.target`; requiere `WAYLAND_DISPLAY`. Una instancia y cero reinicios del servicio registrados. | Conservar el único propietario de arranque. |
| Otros ajustes | IPC activado, splash desactivado, sin includes ni asignación con monitor vacío. | Una salida adicional carece de fallback Carbon explícito en este archivo. |

La consulta `listactive` leyó la asignación efectiva. `listloaded` no es una solicitud válida en la instancia instalada, por lo que no se usó como evidencia. El fondo fijo y discreto funciona en el panel observado. En la muestra de píxeles, aproximadamente el 78 % quedó por debajo de 80/255 de luminancia ponderada y solo el 2,6 % tenía diferencia superior a 32 entre canales. Se percibe como una base oscura poco saturada, aunque no representa literalmente el fondo `#121212` de Carbon. La coherencia visual puede conservarse con un recurso alternativo neutro y un perfil de fondos por equipo. [Configuración e IPC de Hyprpaper](https://wiki.hypr.land/hypr-ecosystem/user/hyprpaper/)

## SDDM

### Servicio, tema y autenticación

`sddm.service` está activa y habilitada. `display-manager.service` es un alias de la misma unidad. La configuración de proveedor en `/usr/lib/sddm/sddm.conf.d/default.conf` declara `DisplayServer=x11` y `ThemeDir=/usr/share/sddm/themes`. `/etc/sddm.conf.d/90-carbon.conf` selecciona `[Theme] Current=carbon`. `/etc/sddm.conf` está ausente. El journal del arranque registra la selección del tema Carbon y un arranque de greeter seguido de un login satisfactorio. La línea de carga menciona `theme.conf`, pero ese archivo no está en el árbol. SDDM anuncia la ruta antes de cargar la configuración opcional. El tema tiene los valores visuales en QML y no los lee de un `theme.conf`. [Precedencia y parámetros en SDDM 0.21](https://github.com/sddm/sddm/blob/v0.21.0/data/man/sddm.conf.rst.in) · [Configuración de temas SDDM](https://github.com/sddm/sddm/wiki/Theming#theme-configuration)

El greeter de este arranque usa X11 según la configuración y el Xorg hijo de SDDM. La sesión del usuario es Wayland y ejecuta `/usr/bin/start-hyprland`. El archivo de sesión Wayland normal está disponible. La alternativa `hyprland-uwsm.desktop` está presente y declara `TryExec=uwsm`, binario ausente en PATH durante la auditoría. Su visibilidad en el selector no se vuelve a comprobar aquí. Los valores de proveedor mantienen la última sesión y el último usuario. Los campos de autologin están vacíos en la configuración examinada. El archivo privado de estado de SDDM no se leyó. El mecanismo de autenticación usa PAM del sistema y debe mantenerse aparte del tema.

### QML activo

`/usr/share/sddm/themes/carbon/metadata.desktop` selecciona `Main.qml`, API de tema 2.0 y Qt 6. No se encontraron auxiliares QML, un archivo `.theme`, `theme.conf` ni `theme.conf.user`. `Main.qml.bak` es una copia histórica y los metadatos no la seleccionan. `qmllint` terminó con código 0 y encontró ocho avisos de acceso no cualificado a objetos de contexto `sddm`, `userModel` y `sessionModel`. Esos objetos los proporciona el greeter. La lectura estática y el login anterior no sustituyen una prueba QML del nuevo diseño en el entorno del greeter. [Objetos y modelos de SDDM](https://github.com/sddm/sddm/wiki/Theming)

| Elemento | Implementación actual | Qué conservar o revisar |
| --- | --- | --- |
| Fondo | JPEG relativo al tema con `PreserveAspectCrop`, `FastBlur` de radio 48 y máscara negra `#75000000`, aproximadamente 46 % de alfa. | Mantener el contraste. Simplificar el efecto y medir su coste si se cambia. |
| Formulario | La raíz declara 1280 × 720. El panel está centrado, tiene un ancho máximo de 460 con 16 px mínimos de margen lateral según la fórmula, margen interno 32 y separación 16. Usa fondo `#1b1b1b` y borde `#606060`. | Las superficies y la geometría cuadrada son reutilizables. Revisar el peso del avatar y la jerarquía del formulario. |
| Avatar y nombre | Avatar 156 × 156 sobre `#252525` con borde `#d6d6d6`. Una comparación con el nombre de cuenta local selecciona el JPEG. Las otras cuentas muestran su inicial. Nombre visible en tamaño 30 y negrita. | Desacoplar la identidad personal. Conservar soporte para cuentas múltiples y un fallback neutro. |
| Fuente | `FontLoader` usa una copia relativa de Noto Sans Regular. Se confirmó la familia de la TTF. | Mantener la legibilidad y documentar la procedencia y licencia si la fuente se distribuye. |
| Contraseña y acceso | Campo Fusion de alto 54 en `#101010`, contraseña enmascarada, foco inicial y Enter. Botón de alto 46 y contraste oscuro sobre `#d6d6d6`. Error visible, selección del texto y devolución del foco al campo. | Conservar la señal de error, el recorrido por teclado y la llamada `sddm.login` con los índices seleccionados. |
| Selectores | Fila inferior derecha con selector de usuario de 170 y sesión de 200, margen 24 y separación 12. Los índices iniciales usan `lastIndex` o el primer elemento disponible. Cambiar usuario limpia contraseña y mensaje. | Preservar ambos modelos. Probar solapamientos con el panel a baja resolución y nombres largos. |

Los imports `QtQuick`, Controls/Fusion y Layouts se resuelven con `qt6-declarative`. El desenfoque añade `Qt5Compat.GraphicalEffects` de `qt6-5compat`. Ambos módulos están instalados. El resultado depende del greeter Qt 6 y su renderizado. No se observó el tema después de cambiar escala o monitor. [Qt FastBlur](https://doc.qt.io/qt-6/qml-qt5compat-graphicaleffects-fastblur.html)

## Archivos, copias y recursos

| Artefacto | Estado y procedencia |
| --- | --- |
| `~/.config/hypr/{hyprlock,hyprpaper,hypridle}.conf` | Activos por precedencia de usuario. Coinciden byte a byte con `dotfiles/.config/hypr/` y con el tar privado verificado. Sus `.bak` difieren y quedan como historial. |
| `~/.config/hypr/hyprland.lua` | Coincide con Git. Define el atajo de Hyprlock. Hyprpaper y Hypridle usan las unidades de usuario, cuyos enlaces están representados en el respaldo. |
| `~/imagenes/wallpapers/ado1.jpg` | JPEG privado, legible, 1920 × 1200. El archivo se declara con ruta absoluta en Hyprlock y Hyprpaper. Su contenido coincide byte a byte con las copias SDDM. |
| `~/imagenes/perfil/ado-perfil.jpeg` | JPEG privado, legible, 736 × 736. Ruta absoluta en Hyprlock y copia relativa en ambos árboles SDDM. |
| `/usr/share/sddm/themes/carbon/` | Tema en uso, propiedad de root y con seis archivos. `Main.qml` no pertenece a un paquete. La copia de sistema contiene recursos propios con permisos de lectura. |
| `~/.local/share/sddm/themes/carbon/` | Copia editable de usuario. Los seis archivos coinciden byte a byte con los del árbol de sistema. No forma parte de la ruta efectiva del greeter. Cinco archivos activos están en el respaldo base, junto con los JPEG originales. |
| `/etc/sddm.conf.d/90-carbon.conf` y PAM | Selección del tema y archivos de autenticación de sistema. Fuera de Git y de la copia privada HOME examinada. Requieren respaldo administrado separado antes de un despliegue. |

No se identificó un mecanismo de sincronización de las dos copias SDDM. Los recursos visuales son autocontenidos dentro del tema instalado y permiten que SDDM funcione sin leer el HOME. La condición literal de cuenta impide que se comporte igual en otro equipo hasta parametrizarla. Los JPEG y el nombre literal quedan fuera del futuro árbol público a menos que el usuario elija expresamente su distribución.

## Riesgos y recuperación

| Componente | Confirmado | Probable | Potencial |
| --- | --- | --- | --- |
| Hyprlock | Dos rutas absolutas personales y varias entradas funcionales hacia el mismo binario. Los colores declarados del fondo y de la entrada pertenecen a capas distintas. | Una imagen más clara o un cambio de blur puede reducir legibilidad. Identidad y reloj pueden competir con la foto. | Configuración inválida, fallo del fondo o dependencia de fuente que afecte el bloqueo. Widgets fuera de área en salidas pequeñas. Carrera entre disparadores. |
| Hyprpaper | Solo `eDP-1`, una imagen privada y ninguna asignación de respaldo. | En otro equipo o con un monitor externo, la configuración puede dejar una salida sin fondo Carbon. | Una ruta removida o una unidad sin `WAYLAND_DISPLAY` puede dejar el fondo de proveedor. Los tres fondos pueden divergir si se sustituyen por separado. |
| SDDM | Dos copias iguales y sin sincronización identificada. Avatar ligado a una cuenta. QML y selección activos requieren administración de sistema. | Editar la copia HOME por sí sola no produce el resultado que verá el greeter. A escala alta o con poco espacio puede solaparse la fila inferior. | Import QML faltante, error de tema, incompatibilidad de render o mal cambio de `Current` que impida usar el login gráfico. Es el componente de mayor impacto. |

### Recuperación planificada

1. Antes de una futura prueba real, verificar un TTY funcional con una cuenta autorizada y conservar por separado el drop-in de selección, todo el tema Carbon de sistema y sus atributos. La copia privada HOME sirve para contrastar archivos. El respaldo administrado de sistema debe poder restaurarse como conjunto.
2. Ante un fallo de greeter, cambiar a un TTY disponible, por ejemplo con `Ctrl + Alt + F3` donde esa asignación esté habilitada. Desde TTY se puede consultar `systemctl status sddm.service` y el journal del arranque. La sesión gráfica y el greeter son estados distintos. Leer primero el motivo y evitar interrumpir una sesión gráfica útil.
3. Una persona con autorización administrativa podría restaurar el drop-in y el árbol conocido, o volver al tema embebido mediante `[Theme] Current=` en la configuración local efectiva. También hay temas de proveedor instalados. Todo candidato de recuperación debe comprobarse antes de depender de él. Verificar precedencia, legibilidad, propietarios y módulos QML. [Tema embebido y precedencia de SDDM](https://github.com/sddm/sddm/blob/v0.21.0/data/man/sddm.conf.rst.in)
4. Una nueva prueba de arranque del greeter requiere autorización propia y acceso alternativo conservado. Para Hyprlock y Hyprpaper, la recuperación futura debe restaurar primero la configuración y sus recursos de usuario desde el tar verificado. Probar la sintaxis y las rutas en staging antes de validar bloqueo o recarga. [Plan de respaldo Carbon](BACKUP-PLAN.md)

## Compatibilidad con Carbon y estrategias

Hyprlock ya usa `#1b1b1b`, `#d6d6d6`, `#f5f5f5` y radio 0. Conviene reaprovechar el campo legible y el estado de error, y replantear el peso del avatar, el reloj y la oscuridad del fondo. Hyprpaper aporta continuidad y una imagen oscura discreta. Puede conservar su unidad y ajuste de pantalla, con recursos intercambiables por perfil. SDDM comparte `#1b1b1b`, `#252525`, `#d6d6d6`, `#f5f5f5` y superficies rectas. Los bordes `#606060`, el fondo de entrada `#101010`, el desenfoque y su tratamiento del avatar son decisiones locales que deben justificarse por legibilidad y funcionamiento antes de rediseñarlos. `#121212` y `#333333` siguen siendo referencias para fondo y borde compartidos.

| Opción | Ventajas | Riesgo y complejidad | Despliegue y rollback |
| --- | --- | --- | --- |
| **A · Conservación parcial** | Reutiliza composición, autenticación y unidades. Alinea con Carbon colores y recursos de mayor impacto. | Baja para Hyprpaper y media para login y bloqueo. Puede conservar una composición que el usuario ya considera poco satisfactoria. | Cambios pequeños con restauración por archivo y recurso. SDDM conserva su paso administrativo aparte. |
| **B · Rediseño controlado** | Permite revisar jerarquía, tipografía y estados visuales a fondo. Mantiene las llamadas y modelos funcionales. | Media en Hyprlock y alta en SDDM. Precisa validación de teclado, estados, resoluciones y arranque protegido. | Candidatos en staging por componente y restauración por conjunto de configuración y recursos. |
| **C · Reestructuración completa** | Identidad central coherente, fondos neutros y personalización por equipo. Reduce copias editables y dependencias del HOME en el greeter. | Alta. Los formatos, contextos de ejecución y permisos son distintos. Una publicación conjunta aumentaría el alcance de fallo. | Generación común y publicación separada. La sesión de usuario y el árbol root de SDDM tienen respaldos, validación y rollback independientes. |

**Recomendación**. Empezar por **B para Hyprlock y SDDM y A para Hyprpaper**, con la separación de recursos de C como objetivo incremental. Reusar `theme.json` para colores y geometría compatibles. Resolver imágenes y asignaciones de monitor en un perfil de usuario. Para SDDM, usar un tema autocontenido en staging con rutas relativas, una fuente editable de QML y un respaldo de sistema. El greeter no debe depender de la disponibilidad del HOME del usuario que se autenticará.

**Alcance propuesto para CARBON-007-A.1**. Preparar alternativas de composición de Hyprlock y un perfil neutral de fondos, con estados y datos ficticios. Medir legibilidad a escala 1 y en una geometría de prueba distinta, definir fallback de wallpaper y acordar criterios para reloj, fecha y avatar. Mantener las pruebas de SDDM para una fase independiente, con validación QML y greeter aislado antes de planificar acceso desde TTY. No se produjeron candidatos en esta auditoría.

## Protección de componentes existentes

Las comparaciones incluyeron Waybar, Wofi, Rofi, Mako, GTK, Kitty, Dolphin, Hyprland Lua, Hypridle y los scripts de usuario. Se comprobaron los 17 hashes de la base anterior, los archivos de sesión examinados, los servicios relevantes y el valor de GTK Dark. La consulta de estado se repitió tras redactar el informe. La auditoría solo añadió este Markdown. No se probaron bloqueos, autenticaciones, recargas ni cambios de fondo.

## Decisiones pendientes del usuario

1. Elegir si el avatar y el nombre local deben conservarse, quedar como opción de perfil o sustituirse por una identidad neutra.
2. Elegir si Carbon debe proporcionar un fondo común para escritorio, bloqueo y login, y si el JPEG actual debe seguir disponible como variante privada.
3. Definir qué información debe mostrar el bloqueo, en particular reloj, fecha y estados visibles, y si se prefiere un fondo plano o un efecto discreto.
4. Aprobar el alcance de A.1 y reservar la validación de SDDM y la recuperación desde TTY para una etapa independiente.
