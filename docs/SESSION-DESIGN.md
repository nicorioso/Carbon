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

- **Focus** quedó seleccionado visualmente para v1 en A.2. La validación funcional del bloqueo sigue pendiente.
- Aprobar la dirección del futuro wallpaper oficial. Decidir si el JPEG actual seguirá disponible como opción privada.
- Confirmar los tamaños y escalas que debe cubrir el diseño antes de una prueba nativa.

## CARBON-007-A.2 — Focus seleccionado y recuperación ensayada

El usuario seleccionó **Carbon Focus** como diseño visual. Se verificaron `feature/carbon-007-session-design`, la implementación `8d0c91f`, la auditoría `dc6b44f` y `main` en `3e94791`. Las configuraciones activas de Hyprlock, Hypridle, Hyprpaper y Hyprland Lua coincidieron con las copias versionadas. `Super + L` y los disparadores de Hypridle siguen usando el mismo binario y archivo de usuario. No se cambió la configuración activa.

### Candidato y compatibilidad

Se generan dos bundles de Focus con Carbon Theme Engine y un tercero desde un archivo de la revisión `8d0c91f`. Los tres coinciden byte a byte con el bundle revisado de A.1. El SHA-256 del `hyprlock.conf` de Focus es `a88d3da177c212f09c13188ab2587848dbd24b02d725f1f1f6faeadea583d310`. El analizador de pruebas con Hyprlang 0.6.8 aceptó un fondo, dos etiquetas y un campo. No se encontró una opción de validación de configuración independiente en el CLI de Hyprlock 0.9.7. Las opciones `--display` y `--config` seleccionan destino y archivo para una ejecución del locker. [CLI de Hyprlock 0.9.7](https://github.com/hyprwm/hyprlock/blob/v0.9.7/src/main.cpp)

| Elemento | Configuración actual | Focus verificado |
| --- | --- | --- |
| Fondo | JPEG personal, tres pasadas de blur, brillo 0.55. | Fondo plano `#121212`, cero blur, ruta vacía. No necesita imagen externa. |
| Identidad | Avatar de 144 y etiqueta con usuario. | Se omiten ambos elementos. |
| Reloj y fecha | Reloj nativo de tamaño 38 sin fecha separada. | Reloj `$TIME` de tamaño 100 y fecha secundaria numérica. |
| Campo | 340 × 52, radio 0, borde de 2, placeholder y texto de fallo PAM. | 312 × 52, misma altura y esquinas, visible al vaciarse, estado `Verificando…` y mensaje de rechazo con `$PAMFAIL`. |
| Entrada y autenticación | Cursor oculto, interacción Wayland y módulo PAM `hyprlock` que incluye `login`. | Se conserva el bloque general, un campo nativo de contraseña y el módulo PAM existente. El candidato no introduce opciones de autenticación ni scripts de desbloqueo. |

Fontconfig confirmó Noto Sans Regular y el comando fijo `date +%d/%m/%Y` devolvió la fecha esperada. Los colores del reloj y fecha mantienen contraste nominal alto con el fondo plano. Brave pasó **20 combinaciones de Focus** entre 1920 × 1080 y 1024 × 600, formatos breve y largo y cinco estados ficticios. En Hyprlock el foco es propio del locker y los puntos, el estado de verificación y el error dependen de su máquina de estados. El HTML simula su aspecto. El texto de PAM, el foco de teclado real, el escalado y la altura de los glifos nativos requieren comprobarse en una sesión autorizada.

Hyprpaper sigue activo con el JPEG personal en `eDP-1`. Se conserva el PNG neutro de A.1 como recurso experimental en staging. Focus funciona con color plano y no lee ese PNG. SDDM conserva sus dos copias, recursos y selección vigentes. La verificación de integridad incluye esos recursos y las personalizaciones protegidas.

### Evidencia del estado actual y del aislamiento

El journal del arranque contiene **cuatro ciclos completos de bloqueo y desbloqueo** de procesos Hyprlock sin flags, verificados por identificador de proceso. La configuración activa coincide con la línea base y no se ejecutaron bloqueos ni pruebas con credenciales en esta etapa. El historial acredita el funcionamiento observado anteriormente. Queda por verificar Focus.

Un Hyprland anidado arrancó en Bubblewrap con HOME, XDG, red y runtime separados y sin acceso a los dispositivos de control DRM del sistema. Una sonda de registro se conectó exclusivamente al socket anidado y observó `ext_session_lock_manager_v1` v1. La sonda solo enumeró interfaces. No solicitó un bloqueo ni lanzó Hyprlock. Esto permite plantear una prueba gráfica futura en un compositor contenible. Una validación de PAM requeriría un entorno independiente con una identidad legítima y autorización. El anidamiento gráfico y la enumeración del protocolo no prueban autenticación, y no se simuló ningún PAM. [Protocolo de bloqueo de sesión](https://wayland.app/protocols/ext-session-lock-v1)

No se repitió un bloqueo ni se cambió de TTY durante la auditoría. Logind indica `CanTTY=yes`, existen `/dev/tty2` y `/dev/tty3` y están disponibles la unidad getty y `/usr/bin/login`. La sesión gráfica se observó en `tty1` y `getty@tty3` estaba inactiva. Con las consolas automáticas del sistema, una TTY distinta es una vía de recuperación por comprobar. No se observó un inicio de sesión TTY propio. La persona usuaria debe confirmar que puede autenticar su cuenta legítima en esa consola y volver al escritorio antes de autorizar la instalación.

### Respaldo privado y ensayo de restauración

El directorio privado de respaldo tiene permisos `0700`. Contiene `original.conf`, `focus.conf`, `manifest.txt`, `SHA256SUMS` y `replace-config.sh`. El original tiene SHA-256 `cc20c7e3de65ac9a8c1252cd42dc7b607b166a8f4c81e659da71d5faa71da531`, UID y GID originales, modo `0644` y un enlace. La copia original conservó ese contenido y sus atributos. El manifiesto y el auxiliar tienen checksum.

El modo `rehearse` ejecutó los reemplazos original → Focus → original exclusivamente sobre una copia privada de prueba, con temporales adyacentes y renombre atómico. Cada transición comprobó contenido, UID, GID y modo antes y después. El archivo activo conserva el hash original. El ensayo permite validar el procedimiento de archivo sin alterar la sesión.

### Instalación futura, con autorización separada

1. Antes de instalar, guardar el trabajo y confirmar el acceso alternativo. Como prueba manual previa y separada del bloqueo, cambiar a una TTY disponible, por ejemplo `Ctrl + Alt + F3`, iniciar sesión con la cuenta legítima y comprobar lectura del manifiesto. Volver a la sesión gráfica en su VT real. Si la consola o el login fallan, dejar el original activo.
2. Abrir la sesión gráfica que usará Focus y mantener control de la siguiente oportunidad de bloqueo. Hypridle permanece activo y **una vez instalado Focus podrá usarlo automáticamente a los 300 s de inactividad, ante una solicitud de bloqueo o antes de suspender**. La separación entre reemplazo y prueba manual no inhibe ese comportamiento. Solo autorizar la instalación cuando el acceso alternativo y esa exposición estén aceptados.
3. Verificar el respaldo y que el destino sigue siendo el original. En la terminal de la cuenta propietaria, la comprobación siguiente es de solo lectura.

   ```bash
   backup="/ruta/al/respaldo-privado"
   (cd "$backup" && sha256sum --strict -c SHA256SUMS)
   bash "$backup/replace-config.sh" verify
   ```

4. Solo tras autorización explícita para instalar, ejecutar `bash "$backup/replace-config.sh" install`. El auxiliar comprueba los hashes y que no haya un Hyprlock propio abierto, crea un temporal al lado del destino, aplica los permisos y propietario del original, verifica la copia y sustituye únicamente `~/.config/hypr/hyprlock.conf` por renombre. Comprueba de nuevo que el destino coincide con Focus y muestra su SHA-256. No ejecuta el locker ni recarga sus disparadores. Ante un error, comparar el estado del destino con ambas copias antes de decidir la recuperación.

### Recuperación desde TTY y prueba real posterior

Si la interfaz de bloqueo falla, usar la TTY independiente ya comprobada y autenticar la cuenta por la vía normal de login. Verificar `SHA256SUMS` y ejecutar `bash "$backup/replace-config.sh" restore` con la variable `backup` apuntando al respaldo privado. El auxiliar restaura el original solo si el destino aún coincide con Focus. Comprueba hash y atributos. Si el destino contiene una edición diferente, detenerse y revisar antes de sobrescribirla.

Restaurar el archivo prepara **la siguiente ejecución** del locker. La sesión actualmente bloqueada puede conservar su estado. El cliente de bloqueo y el compositor mantienen la protección de sesión, por lo que matar el proceso no constituye una recuperación. Si la sesión no recupera la entrada normal tras volver al VT gráfico, conservar la TTY autenticada y escalar a recuperación normal de la sesión gráfica con autorización, avisando del posible descarte de trabajo. PAM y el bloqueo mantienen sus protecciones. [Semántica ante desconexión del cliente](https://wayland.app/protocols/ext-session-lock-v1)

Una vez autorizada la primera prueba real y con la TTY lista, comprobar `Super + L`, reloj y fecha, centrado, legibilidad, campo presente antes de escribir, indicadores de entrada, un error controlado conforme a la política local y desbloqueo normal. Validar inactividad, DPMS y suspensión en una prueba posterior separada. Las credenciales se introducen únicamente en el campo local normal y nunca se registran ni se comparten para auditar. Hasta esa prueba, Focus tiene aprobación visual del concepto y compatibilidad estática.

### Regresión e integridad

Pasaron **94 pruebas de Carbon**, **5 de GTK 4**, la matriz Wayland aislada de Carbon, **8 pruebas de sesión** y las **20 combinaciones del prototipo Focus**. La sonda adicional verificó únicamente el anuncio del protocolo anidado. Se verificaron hashes de configuraciones y recursos, estado de servicios, atajos y ausencia de modificaciones activas. Las comprobaciones de esta etapa no incluyen un bloqueo real ni validación de credenciales.

## CARBON-007-A.3 — Preparación del primer despliegue

Focus sigue seleccionado visualmente. La revisión inicial encontró `feature/carbon-007-session-design` limpia en `dd51cf6` y `main` en `3e94791`. Dos generaciones en staging y otra a partir de los archivos de `8d0c91f` son idénticas. El archivo coincide con `focus.conf` del respaldo y conserva SHA-256 `a88d3da177c212f09c13188ab2587848dbd24b02d725f1f1f6faeadea583d310`. Hyprlang comprobó la sintaxis. Se conservaron reloj, fecha, campo cuadrado, indicaciones de verificación y fallo, fondo `#121212` y la ausencia de rutas personales.

El respaldo de A.2 conserva sus checksums y atributos. Pasó `replace-config.sh verify`, que compara el efectivo `~/.config/hypr/hyprlock.conf` con el original respaldado. El auxiliar permanece en el respaldo privado. Durante las lecturas, logind informó `LockedHint=no` para la sesión gráfica y la cuenta tenía cero procesos Hyprlock. El archivo activo sigue siendo el original.

### Punto de control de TTY

La sesión local Wayland de SDDM está en `tty1`. El equipo anuncia `CanTTY=yes` y la unidad getty de `tty3` está disponible e inactiva. Estos datos acreditan una vía que puede comprobarse. El inicio de sesión autenticado y el retorno al escritorio siguen pendientes de confirmación personal.

Antes de una operación de despliegue, la persona usuaria debe confirmar expresamente que tiene el trabajo guardado, inició sesión mediante la vía legítima en una TTY independiente, conoce la ruta del auxiliar de recuperación y volvió correctamente a Hyprland. La preparación termina en ese punto de control. Después se requiere autorización específica para detener temporalmente Hypridle y autorización expresa para instalar. La primera prueba de bloqueo se autoriza aparte.

### Control temporal de Hypridle

La unidad de proveedor `hypridle.service` está `active/running` y `enabled`, con PID 916, cero reinicios, sin drop-ins, sin disparadores de activación y con parada y arranque manual permitidos. El target gráfico la solicita. Waybar e Hyprpaper dependen de sus propios requisitos del target gráfico y carecen de una relación de parada con Hypridle. La unidad declara `Restart=on-failure`. Una parada explícita mediante systemd queda fuera de esa política. [Política de reinicio de systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html#Restart=)

El código de Hypridle 0.1.8 distingue los inhibidores de inactividad de los callbacks que escuchan solicitudes de bloqueo y preparación para suspensión. Un inhibidor de idle puede aplazar temporizadores, pero no controla por sí solo esas otras vías. La estrategia propuesta es una parada temporal y autorizada de **solo** `hypridle.service`, con retorno a `active/running` al terminar la ventana. [Callbacks e inhibición en Hypridle 0.1.8](https://github.com/hyprwm/hypridle/blob/v0.1.8/src/core/Hypridle.cpp)

La pausa suspendería temporalmente el bloqueo por inactividad a los 300 s, el disparador de DPMS a los 420 s y la suspensión por inactividad a los 900 s, así como los callbacks de bloqueo y antes y después de dormir. Se observó un inhibidor `sleep` en modo `delay` mantenido por Hypridle. Al parar el daemon se perderá esa espera y podrían seguir actuando fuentes externas de suspensión. Durante la ventana autorizada se debe mantener la sesión atendida, con la tapa abierta, evitando suspender y sin confiar en solicitudes de bloqueo indirectas. El atajo `Super + L` seguirá operativo y queda reservado para la prueba autorizada. Ningún archivo de la unidad, regla de inactividad, PAM o atajo requiere cambios.

### Secuencia futura y salida de la ventana

1. Una vez confirmada la TTY, capturar nuevamente `ActiveState`, `SubState`, `UnitFileState`, `MainPID` e `InvocationID` mediante `systemctl --user show hypridle.service`. Confirmar que la sesión gráfica sigue desbloqueada y que los hashes y atributos originales coinciden. Si el estado cambió respecto de la línea base de la operación, revisarlo antes de seguir.
2. Con autorización específica, ejecutar `systemctl --user stop hypridle.service`. Confirmar `inactive/dead`, `MainPID=0` y cero procesos Hypridle de la cuenta. Comprobar de nuevo cero Hyprlock y `LockedHint=no`. Si aparece un proceso nuevo, cambia la sesión o queda una vía automática activa, detenerse antes de instalar.
3. Con autorización de instalación, ejecutar `bash "$backup/replace-config.sh" install` con la variable `backup` apuntando al respaldo privado. Confirmar el SHA-256 de Focus, UID/GID y modo originales, y que Hypridle sigue parada. Mantener la vía TTY disponible. Solicitar por separado la prueba manual de `Super + L`, reloj, fecha, centrado, campo, foco, error controlado, autenticación normal y retorno al escritorio.
4. Si la prueba se aprueba, conservar Focus y devolver la unidad al estado anterior con `systemctl --user start hypridle.service` cuando la sesión vuelva a estar desbloqueada. Si la prueba se aplaza, se cancela o falla, cerrar la ventana de intervención. Si el auxiliar ya instaló Focus, restaurar primero el original con `replace-config.sh restore` desde la cuenta legítima, usando la TTY validada si hace falta. Si el destino conserva el original, verificarlo con `replace-config.sh verify`. Arrancar Hypridle si estaba activa al inicio. Verificar `active/running`, la misma habilitación previa y una sola instancia. Un PID y una invocación nuevos son esperables y los temporizadores vuelven a contarse desde el arranque.
5. Si la restauración del archivo falla o falta recuperación normal de una sesión bloqueada, conservar la TTY autenticada y notificar el estado. No volver a habilitar los disparadores sobre un archivo de integridad desconocida. Restaurar `hyprlock.conf` solo afecta al próximo inicio del locker. La sesión ya bloqueada depende de la autenticación normal y de la recuperación legítima de sesión descrita en A.2.

### Resultado de preparación

Se verificaron los hashes de Waybar, Wofi, Rofi, Mako, GTK, Kitty, Dolphin y los archivos de sesión protegidos. Hyprpaper conserva el JPEG de `eDP-1`, GTK Dark sigue en `prefer-dark` y el portal publica `1`. Se compararon ambas copias SDDM. Esta etapa dejó Hypridle activa, el original instalado y los servicios sin cambios. La instalación, el primer bloqueo y la aprobación funcional siguen pendientes.

En A.3 pasaron 102 pruebas automatizadas (63 del motor y temas, 16 de interacciones, 15 de capturas y 8 de experiencia de sesión), junto con `git diff --check`. Las comprobaciones causales de GTK 4, la matriz Wayland y las revisiones visuales de los prototipos corresponden a etapas anteriores. La verificación de Hyprlang no certifica la autenticación PAM ni el renderizado real de Hyprlock.

### Instalación autorizada de Focus

El usuario confirmó el acceso autenticado a una TTY independiente, el regreso a Hyprland, el trabajo guardado y la disponibilidad del auxiliar. Autorizó la parada temporal de Hypridle y el reemplazo de la configuración. La prueba real de bloqueo quedó pendiente de autorización aparte.

La revisión de unidades, temporizadores, procesos y configuraciones locales encontró que Hypridle gestiona los disparadores automáticos examinados. El atajo de Hyprland conserva su invocación manual. Antes de la instalación, la unidad estaba `active/running` y `enabled`, con PID 939 e invocación `380825327755498fa01f994a582adf72`. Después de detenerla quedó `inactive/dead` y `enabled`, con `MainPID=0` y sin procesos Hypridle residuales. Hasta reanudarla siguen pausadas sus acciones de bloqueo, apagado de pantalla y suspensión por inactividad. Mantener la sesión atendida durante esa ventana.

El auxiliar comprobó su manifiesto y sustituyó `~/.config/hypr/hyprlock.conf` mediante renombre atómico en el mismo dispositivo. El archivo instalado coincide byte a byte con Focus y conserva UID y GID originales, modo `0644` y un enlace. Su SHA-256 es `a88d3da177c212f09c13188ab2587848dbd24b02d725f1f1f6faeadea583d310`. El original, el candidato, el manifiesto y el auxiliar volvieron a pasar la verificación del respaldo privado. Hyprland respondió a IPC y logind seguía indicando `LockedHint=no`. Los hashes protegidos, la preferencia GTK Dark, el fondo de Hyprpaper y el estado de los servicios ajenos comprobados conservaron sus valores.

Pasaron 102 pruebas automatizadas antes de abrir la ventana de instalación. El primer bloqueo manual, la comprobación visual y la autenticación real quedan pendientes. Una vez aprobada esa prueba y con la sesión de nuevo desbloqueada, ejecutar `systemctl --user start hypridle.service` y comprobar `active/running` y `enabled`. Si la prueba se aplaza o se cancela, restaurar primero el original con `replace-config.sh restore`, comprobarlo con `replace-config.sh verify` y reanudar Hypridle para cerrar la ventana.


## CARBON-007-A.5 — Cierre técnico de Carbon Focus

Carbon Focus es el diseño aprobado para Hyprlock. El usuario confirmó la apariencia, el funcionamiento general, el bloqueo manual, el desbloqueo satisfactorio y la restauración de los servicios. Esta aprobación corresponde a la sesión probada. La validación de otras resoluciones, escalado fraccional, configuraciones multimonitor y ciclos automáticos de bloqueo o suspensión queda pendiente.

El archivo activo coincide con dos generaciones independientes del destino `session-focus`. Su SHA-256 es `a88d3da177c212f09c13188ab2587848dbd24b02d725f1f1f6faeadea583d310` y conserva el propietario, el grupo y el modo `0644`. Hypridle volvió a `active/running` y `enabled` con una sola instancia. La sesión quedó desbloqueada. Las 102 pruebas automatizadas incluyen 63 de temas, 16 de interacciones, 15 de capturas y 8 de experiencia de sesión, incluido el análisis de Focus con Hyprlang.

El manifiesto privado confirma la integridad del original y del auxiliar. Su modo `verify` comprueba primero los hashes del respaldo y luego compara el archivo activo con **el original**. Con Focus instalado esa comparación termina con código 1, como se comprobó en el cierre. Para verificar la instalación se compara el destino con `focus.conf` y su SHA-256. Tras un rollback, `verify` debe volver a terminar con código 0.

Carbon Identity y las propuestas de Hyprpaper, incluido el PNG técnico, se conservan como material experimental de staging. El fondo activo de Hyprpaper y la configuración de SDDM se conservaron. El rediseño de SDDM queda pendiente. [Instalación y rollback de Focus](INSTALL.md#hyprlock-carbon-focus)
