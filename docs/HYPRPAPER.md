# CARBON-007-B · Hyprpaper y Carbon Plane

## Estado y destino

Carbon Plane es el fondo oficial de Carbon v1. Se instaló en B.3 y el usuario confirmó su apariencia y funcionamiento en la sesión real. B.4 cierra la integración con Carbon Plane activo en `eDP-1`. La copia histórica de `dotfiles/.config/hypr/hyprpaper.conf` documenta la instalación previa. El candidato portable se genera a partir de [hyprpaper-plane.conf.tmpl](../templates/theme/hyprpaper-plane.conf.tmpl).

| Elemento | Ubicación |
|---|---|
| PNG versionado | `assets/wallpapers/carbon-v1/plane/wallpaper.png` |
| PNG publicado | `${XDG_DATA_HOME:-$HOME/.local/share}/carbon/wallpapers/carbon-v1/carbon-plane.png` |
| Configuración nativa esperada | `${XDG_CONFIG_HOME:-$HOME/.config}/hypr/hyprpaper.conf` |
| Unidad actual | `hyprpaper.service` de usuario |
| Salida observada | `eDP-1`, 1920 × 1080, escala 1 |

La instalación observada usa Hyprpaper 0.8.5 y Hyprlang 0.6.8. Ambos bloques usan `cover` y comparten el PNG oficial. El bloque explícito de `eDP-1` tiene prioridad y `*` cubre las salidas sin bloque propio, incluidas salidas incorporadas después según el matcher de esa versión. La plantilla conserva IPC habilitado y splash deshabilitado. En esta ruta de carga Hyprpaper resuelve la imagen sin usar como base la carpeta del archivo de configuración. El generador materializa la ruta absoluta derivada de XDG en el archivo privado de staging. [Resolución de rutas en 0.8.5](https://github.com/hyprwm/hyprpaper/blob/v0.8.5/src/config/ConfigManager.cpp) · [Matcher de 0.8.5](https://github.com/hyprwm/hyprpaper/blob/v0.8.5/src/config/WallpaperMatcher.cpp)

## Preparar y revisar en staging

Desde la raíz de Carbon:

```bash
umask 077
mkdir -p staging
work=$(mktemp -d staging/carbon-plane.XXXXXXXX)
asset=$(python3 -B prototypes/hyprpaper/stage-plane.py --output "$work/candidate")
sha256sum "$work/candidate/carbon-plane.png"
python3 -B -m unittest discover -s tests/session-design
```

El generador solo escribe el bundle indicado. Comprueba la identidad de la exportación aprobada, deja el archivo candidato con modo `0600` y admite `--data-home` para un ensayo aislado. Para el despliegue, usar el XDG efectivo del proceso de usuario. Confirmar el directorio de configuración y el comando real de la unidad, incluidas las opciones `--config` y los drop-ins. El parser de pruebas usa Hyprlang nativo con el subconjunto de campos del candidato. Las pruebas publican una copia en un XDG temporal para comprobar las dos rutas y comprueban que el parser de pruebas rechaza la configuración cuando la imagen está ausente.

## Despliegue futuro con autorización explícita

La comprobación local de la unidad devolvió `CanReload=no`. El CLI de 0.8.5 ofrece `hyprctl hyprpaper wallpaper`, que modifica la asignación en memoria. Para aplicar el archivo completo y comprobar su persistencia, programar un reinicio controlado de **solo** `hyprpaper.service`, con una posible interrupción visual breve. Guardar el estado previo de actividad y habilitación. La habilitación y la definición de la unidad se preservan durante todo el procedimiento. [IPC de Hyprpaper](https://wiki.hypr.land/0.56.0/hypr-ecosystem/hyprpaper/#ipc)

1. Registrar en un directorio privado de respaldo las rutas efectivas, el estado de la unidad y el SHA-256, modo, UID y GID de la configuración original, del JPEG referenciado y de cualquier PNG preexistente en el destino oficial. Guardar copias con `cp -a` bajo nombres explícitos y verificar cada copia. Registrar los destinos ausentes. Si aparece un enlace, un destino de otro propietario o una ruta distinta de la auditada, resolverlo antes de publicar.
2. Publicar primero el PNG. Si ya existe un archivo regular idéntico, reutilizarlo y registrar que era preexistente. Si existe uno distinto, detenerse y resolver la colisión. Si falta, crear un temporal adyacente con el PNG verificado y modo `0644`, y publicarlo con `ln -T -- TEMPORAL DESTINO`. Retirar el temporal después del enlace. Este enlace exclusivo evita sobrescribir un archivo que aparezca durante la publicación. El JPEG se conserva en su ruta.
3. Cotejar de nuevo la configuración activa con el respaldo. Preparar el candidato en un temporal adyacente, con el modo, UID y GID del original, o modo `0600` para un destino inicialmente ausente. Verificar que apunta al PNG publicado y comparar el temporal con el candidato antes de sustituir el archivo con `mv -T -- TEMPORAL DESTINO`. Guardar los hashes de lo publicado y el registro de qué se creó en esta tanda.
4. Con la unidad inicialmente activa, ejecutar `systemctl --user restart hyprpaper.service`. Si estaba inactiva, conservar ese estado salvo autorización para iniciarla. Confirmar `active/running`, una sola instancia, journal, capa y apariencia en `eDP-1`. Consultar `hyprctl hyprpaper listactive` y cotejar la ruta absoluta que devuelve con el PNG publicado. Probar otra salida y el siguiente inicio de sesión solo dentro de la ventana aprobada. La asignación en memoria por IPC puede diferir del archivo previo. Registrar cualquier asignación manual que deba recuperarse antes de reiniciar.

## Rollback

1. Comparar los destinos con los hashes publicados. Conservar cualquier edición posterior y resolverla antes de continuar. Verificar el JPEG original. Si falta, reponerlo desde el respaldo verificado en su ruta original con atributos equivalentes. Si difiere, revisar si hubo una edición legítima antes de restaurarlo.
2. Restaurar la configuración original desde un temporal adyacente con `cp -a` y `mv -T`. Si el archivo estaba inicialmente ausente, retirar de la ruta nativa el candidato cotejado y guardarlo en el respaldo. Comparar otra vez SHA-256, modo, UID y GID.
3. Si Hyprpaper estaba activo, reiniciarlo tras restaurar su archivo y comprobar que vuelve al estado activo y al fondo anterior. Si estaba inactivo, detenerlo si se inició durante la prueba. Comprobar la asignación anterior con `hyprctl hyprpaper listactive` y confirmar que se conserva la habilitación previa. La recuperación de una asignación previa hecha por IPC requiere el registro del paso 4 anterior.
4. Si el PNG fue creado por esta tanda y ningún otro consumidor lo usa, retirarlo después de recuperar el servicio, cotejando su hash y guardándolo en el respaldo. Conservar un PNG que ya existía. Verificar que el JPEG privado y su configuración siguen disponibles.

## Despliegue y cierre verificados

B.3 comprobó por IPC que el JPEG privado era el fondo previo y guardó, fuera del repositorio, la configuración, el recurso anterior, sus hashes y atributos, y el estado de la unidad. Se publicó el PNG oficial antes de sustituir atómicamente la configuración con su propietario, grupo y permisos originales. El SHA-256 del PNG publicado es `679969df1d5096ef4a62fa8da1efa8b416d248dec358cfeb89f39026a36f7e7a`.

El único reinicio del despliegue fue el de `hyprpaper.service`. La unidad quedó habilitada y en `active/running`, con una sola instancia. El journal del arranque no registró errores relevantes. `hyprctl hyprpaper listactive` confirmó Carbon Plane en `eDP-1`, con una capa de 1920 × 1080 a escala 1. El usuario confirmó la visualización y el funcionamiento en esa sesión. Carbon Focus conserva su fondo plano y los demás componentes protegidos conservaron sus archivos.

En B.4 se cotejaron el respaldo, el JPEG original, el PNG instalado, la configuración activa y los componentes protegidos. El rollback se ensayó en copias privadas, con restauración de bytes, modo, UID y GID. El despliegue real concluyó sin necesidad de aplicarlo. El respaldo y el JPEG siguen disponibles. La integración local en `main` conserva el servicio en ejecución.

Pasaron 105 pruebas, incluida la validación del candidato con Hyprlang 0.6.8 y la regeneración del PNG oficial. El comodín se verificó con el parser y el código de Hyprpaper 0.8.5. Quedan pendientes las pruebas en una sesión con varios monitores, escalado fraccional y otras relaciones de aspecto. [Composición y zonas seguras](WALLPAPER-DESIGN.md)
