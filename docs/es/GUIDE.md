# Guía rápida de MK8-online

[Inicio](../../README.es.md) · [English](../en/GUIDE.md) · [Português (Brasil)](../pt-BR/GUIDE.md)

Esta guía corresponde a la [versión 0.9.1](../../README.es.md#descarga). Los manuales completos están en [inglés](../en/GUIDE.md) y [portugués](../pt-BR/GUIDE.md).

- **Empezar** — [Preparar el juego](#preparar-el-juego) · [Mii](#mii) · [Primera carrera](#primera-carrera)
- **Jugar con amigos** — [Pantalla dividida](#pantalla-dividida) · [Infinity](#infinity) · [Rustendo](#rustendo) · [Steam o LAN](#steam-o-lan)
- **Personalizar** — [DLC](#booster-course-pass) · [Mods](#mods) · [Privacidad](#discord-rich-presence)
- **Ayuda** — [Partidas y copias de seguridad](#partidas-y-copias-de-seguridad) · [Solución de problemas](#solución-de-problemas) · [Enviar un informe](#enviar-un-informe)

## Preparar el juego

[Descarga el launcher](../../README.es.md#descarga) y comprueba los [requisitos](../../README.es.md#requisitos). En Linux, descarga también la suma de verificación del paquete. Sigue las instrucciones de [Ubuntu y Steam Deck en inglés](../en/LINUX.md#install) o [en portugués](../pt-BR/LINUX.md).

1. Abre **Instalar → Archivos del juego** y elige una opción.
   - **Paquetes del juego** — Selecciona el juego base y la actualización 4.0.1 en formato NSP o NSZ. Si se te pide, selecciona el archivo `prod.keys` de tu consola.
   - **Carpeta ya extraída** — Elige la carpeta que contiene `exefs`, `romfs` y `control.nacp` o `control/control.nacp`. El launcher debe detectar la versión 4.0.1 con la actualización ya aplicada.
2. Pulsa **Preparar juego**. Si se interrumpe, elige **Reintentar** para aprovechar los pasos completados.
3. [Prepara tu Mii](#mii). Si importaste el DLC, [comprueba el interruptor](#booster-course-pass) antes de jugar.

## Mii

Abre **Perfil Mii** y espera a que termine la descarga. Escribe un nombre, pulsa **Crear Mii**, personalízalo y elige **Guardar Mii**. También puedes elegir **Importar Mii de Switch (.charinfo)**. Espera a que termine la preparación del perfil. Si no aparece la vista previa en 3D, puedes usar las opciones numeradas.

## Discord Rich Presence

Con Discord abierto y el uso compartido de actividad permitido, otros usuarios pueden ver el tiempo de juego, el menú o la sala, el circuito, el modo y el número de jugadores, incluso en una partida local. Para ocultarlo, desactiva **Configuración → Configuración del launcher → Discord Rich Presence** antes de iniciar el juego. Está activo por defecto.

## Primera carrera

1. Para jugar sin cuenta, abre **Jugar**, pulsa la flecha junto a **Iniciar juego** y elige **Iniciar sin conexión**.
2. En la pantalla de título, pulsa un botón del mando del primer jugador o **K** para usar el teclado. Elige el modo de un jugador.
3. Con el teclado, **K** confirma y acelera, **J** vuelve atrás y frena, **A/D** giran, **Q** usa objetos, **E** derrapa y **Enter** pausa. Abre los ajustes con **F1** en el menú principal.

## Pantalla dividida

Para 5 a 8 jugadores, activa **Configuración → Configuración del juego → Experimental → Pantalla dividida local para 5–8 jugadores**, guarda y reinicia el juego. Para 2 a 4, deja esta opción desactivada.

Elige **Multijugador** y el número de jugadores. Pulsa **L + R** en cada mando, **SL + SR** en un Joy-Con individual o **Enter** en el teclado. Solo una persona puede usar el teclado directamente. El primer jugador confirma. Con 5 a 8 jugadores, los demás vuelven a unirse en orden la primera vez.

## Jugar en línea

Desactiva CTGP Deluxe. En **Jugar**, selecciona el servidor y pulsa **Iniciar juego**. Inicia sesión si se te solicita. En el juego, elige el modo en línea. También puedes preparar tu cuenta de antemano.

### Infinity

Abre **En línea → Infinity → Iniciar sesión con Discord**. Al entrar te unes al servidor de Discord de Infinity. Tu cuenta debe tener al menos siete días y debes permanecer en ese servidor. Comprueba que el código coincida en el navegador y el launcher, acepta las reglas y elige un nombre si se te pide. Si el servidor está lleno, espera o pulsa **Salir de la cola**.

### Rustendo

Necesitas una cuenta con correo confirmado en [rustendo.network](https://rustendo.network). Elige **En línea → Rustendo → Iniciar sesión en Rustendo**. Completa el inicio de sesión en el navegador y pulsa **Jugar en Rustendo**. El servicio es experimental.

### Steam o LAN

Cada PC necesita el juego 4.0.1, el mismo ajuste de DLC, CTGP desactivado y un Mii. Para jugar por Steam, inicia sesión y activa **Configuración → Configuración del launcher → Integración con Steam**. Steam mostrará Spacewar.

El anfitrión elige **En línea → Steam → Crear sala** y luego **Invitar**. Los demás aceptan la invitación. Si la entrada automática se detiene, mantén la sala conectada. En el menú principal del juego, mantén **L + R** y pulsa el **stick izquierdo** para mostrar el modo LAN. El anfitrión crea la sala y los demás la eligen. [Guía de salas en inglés](../en/GUIDE.md#steam-rooms-with-friends)

## Booster Course Pass

Comprueba el interruptor en **Jugar → Contenido adicional → Booster Course Pass**. La versión 0.9.1 activa el DLC al verificar la importación o reinstalación. Si lo importaste en la versión 0.9.0 y sigue desactivado, actívalo aquí. Si lo desactivas, seguirá desactivado al actualizar el juego. El selector de archivos puede estar vacío aunque el DLC esté instalado.

Si aún no lo has importado, selecciona tu NSP o NSZ del DLC v65536 y las claves si se solicitan. Pulsa **Importar NSP/NSZ del DLC…** y espera a que termine la verificación. Consulta el resultado en **Mostrar registro**.

## Mods

Cierra el juego y abre **Jugar → Contenido adicional → Mods RomFS**.

1. Descarga un mod compatible con 4.0.1 desde **Explorar GameBanana** o usa un ZIP, RAR o 7Z que ya tengas.
2. Pulsa **Instalar desde archivo**, selecciona el archivo y confirma la instalación.
3. Para conservar el piloto o la pieza original, elige **Usar como → Variante** si está disponible. Para conservar las pistas originales, elige [Pistas adicionales](#pistas-y-arenas-adicionales). Activa el mod y abre el juego.
4. Selecciona al piloto original o pulsa **X** sobre la pieza original. Para ver variantes, desbloquea primero el original y desactiva el modo de 5 a 8 jugadores. CTGP por sí solo desactiva las variantes. La [versión de prueba de pistas adicionales](#pistas-y-arenas-adicionales) permite combinarlas con CTGP.

### Pistas y arenas adicionales

**Solo en versiones de desarrollo.** Prepara o actualiza el juego con este launcher para añadir pistas compatibles de mods de RomFS junto a las originales. La versión 0.9.1 admite los reemplazos normales y el importador de CTGP.

1. En **Mods RomFS**, pulsa **Reemplazo** junto al paquete instalado y elige **Usar como → Pistas adicionales**.
2. Busca por copa, pista o **Arena de batalla**. Selecciona las pistas, edita los nombres si quieres, guarda y activa el paquete.
3. Inicia el juego sin conexión. Pulsa **L/R** en la pantalla de copas de Grand Prix o de carreras VS, o en la de arenas de Batalla. En VS y Batalla, elige las pistas manualmente.

Las pistas y arenas originales completan los huecos. Activa el Pase de pistas extras para las pistas basadas en contenido descargable. Contrarreloj conserva las pistas y los fantasmas originales. Desactiva los paquetes antes de entrar en una sala o jugar en línea.

Cada conjunto de pistas empieza con una copia de la partida normal. Cambiar la selección o el orden de los paquetes puede cambiar la partida activa. Para recuperar tu progreso habitual, desactiva los paquetes y CTGP. Conserva las carpetas `save-tracks-…` en **Abrir partidas activas** si piensas volver al mismo conjunto.

Caben 48 copas adicionales y ocho páginas de arenas. Si combinas paquetes con CTGP, impórtalo en copas nuevas. CTGP ocupa 16 copas. Este modo omite cambios globales en los menús y trofeos. Si una pista depende de parches de código o de otra versión del juego y falla al cargar, desmárcala y reinicia el juego.

Si otro mod reemplaza el menú de pistas o la tabla de objetos, el launcher indica el mod y el archivo. Desactiva ese reemplazo y vuelve a intentarlo. Con pistas adicionales activas, los cambios en **F1 → Mods** requieren cerrar el juego y volver a abrirlo desde el launcher.

Si el informe de un fallo incluye variantes o pistas adicionales, el launcher desactiva juntos los mods señalados. Vuelve a activarlos de uno en uno para identificar la causa.

## Partidas y copias de seguridad

En **Jugar → Partidas guardadas**, elige **Abrir partidas activas** para localizar tu progreso o **Abrir copias de importación** para ver las copias anteriores. Cierra el juego y el launcher antes de copiar los archivos. Para una copia completa, guarda toda la carpeta de datos. Conserva los archivos originales y las claves por separado.

**Importar sustituye la partida del modo elegido.** Con el juego cerrado, elige **Importar partida guardada** y selecciona la carpeta de la cuenta 4.0.1 que contiene directamente `userdata.dat`. Comprueba el destino, **Juego normal** o **CTGP Deluxe**, antes de confirmar. El launcher guarda una copia de la partida anterior.

## Solución de problemas

- **Faltan pistas.** [Comprueba el interruptor del DLC](#booster-course-pass).
- **Hay tirones en la primera vuelta.** Repite el circuito. Si persisten, comprueba los [problemas conocidos en inglés](../en/STATUS.md#open-items).
- **El juego se bloquea.** Déjalo abierto y vuelve al launcher con **Alt+Tab** para crear un informe.

## Enviar un informe

Para investigar tirones en Windows, elige el perfil **Rendimiento**. Con el runtime actualizado, este perfil registra los totales de memoria. **Gráficos** analiza la memoria en detalle cada diez segundos y puede provocar una breve pausa.

Antes de iniciar otra partida, elige **Soporte → Crear informe**. Si puedes reproducir el problema, activa **Soporte → Modo de depuración** antes de iniciar el juego, elige un perfil, pulsa **F10** cuando ocurra y sigue jugando cinco segundos. Después crea el informe.

**Revisa el ZIP antes de compartirlo.** Puede incluir registros anteriores, nombres, rutas y capturas opcionales sin ocultar datos. Elimina la información privada. Nunca publiques archivos del juego, partidas ni claves. [Abre una incidencia](https://github.com/Vnnc1/MK8-online/issues/new) con los pasos, la versión, el sistema, la CPU, la GPU y el informe revisado.
