<div align="center">

<img src="docs/tag-ratone-tend.png" alt="RatOne" width="160">

# MK8-online

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español**

</div>

Juega a **Mario Kart 8 Deluxe** de forma nativa en Windows o Linux. El launcher usa la recompilación estática para crear un ejecutable de PC a partir de tu copia del juego. Puedes jugar en solitario, en pantalla dividida o en línea.

> **Necesitas tu propia copia con la actualización 4.0.1.** El proyecto no incluye archivos del juego, claves de la consola, partidas guardadas ni código recompilado del juego.

## Descarga

**[Versión 0.9.0][release]** · [Notas de la versión](docs/releases/0.9.0.md) · [Todas las versiones](https://github.com/Vnnc1/MK8-online/releases)

| Sistema | Elige un paquete |
| --- | --- |
| Windows x64 | [Instalador][setup] · [ZIP portátil][portable] |
| Linux amd64 | [AppImage][appimage] · [tar.gz][tar] |

En **Windows**, ejecuta el instalador. Para usar el modo portátil, extrae el ZIP en una carpeta con permisos de escritura y abre `Launcher.exe`. Deja `portable.txt` en la misma carpeta.

En **Linux**, sigue la [guía de instalación](docs/en/LINUX.md) o las [instrucciones para Steam Deck](docs/en/LINUX.md#steam-deck-ubuntu-via-distrobox). El soporte para Linux es experimental en la versión 0.9.0. Las guías técnicas completas están en inglés y portugués.

**¿Es tu primera vez?** Ve a [Primeros pasos](#primeros-pasos) o a la [guía rápida en español](docs/es/GUIDE.md).

## Cómo actualizar

Conserva la carpeta de datos para mantener tus partidas y ajustes. [Cómo hacer una copia de seguridad](docs/es/GUIDE.md#partidas-y-copias-de-seguridad)

| Cómo instalaste MK8-online | Cómo actualizar |
| --- | --- |
| Instalador de Windows, paquete de Linux o versión portátil de Windows a partir de la 0.9.0 | Haz clic en **Actualización disponible** o busca actualizaciones en **Soporte**. Pulsa **Actualizar ahora** y espera a que el launcher se reinicie. |
| Versión portátil de Windows 0.8.1 o anterior | Elige **Soporte → Descargar ZIP portátil**. Cierra el juego y el launcher y sustituye solo `Launcher.exe`. Conserva el archivo `portable.txt` y la carpeta `portable/`. |
| [RecompLauncher](https://github.com/elripalda/RecompLauncher#readme) | Actualiza MK8-online desde esa aplicación. Espera a que termine la comprobación de la versión. |

Si el launcher te lo pide, elige **Instalar → Actualizar compilación** antes de jugar. El launcher reutiliza los archivos compatibles, pero al actualizar desde la versión 0.8.1 puede ser necesario volver a compilar el juego entero. Conserva `imports/mk8-4.0.1/extracted` y `dlc` en la carpeta de datos. Guarda una copia de los archivos originales y las claves por separado.

## Funciones

- En el launcher, usa la cruceta o la palanca izquierda para navegar, **A** para seleccionar o ajustar, **B** para volver, **LB/RB** para cambiar de pestaña y **LT/RT** para cambiar de subpestaña. Las indicaciones siguen al último mando utilizado. En PlayStation, × selecciona y ○ vuelve. En Switch, B selecciona y A vuelve. En los ajustes del launcher, cambia Auto por Xbox, PlayStation o Switch. La navegación con mando está activada por defecto. Desactívala para ocultar la barra de indicaciones.

- En el menú principal, abre los ajustes con **F1** en el teclado o **Home/Guide** en el mando.
- Crea un Mii, importa una partida guardada o añade el Booster Course Pass.
- Juega en línea con Infinity, Rustendo o tus amigos de Steam.
- Usa el formato ultrapanorámico de hasta 32:9 con un solo piloto local en las carreras compatibles, incluido el modo VS mundial. La generación de fotogramas permite mostrar hasta 120 FPS.
- Asigna los mandos en el juego. Usa teclado y ratón, Joy-Con juntos o por separado, mandos Pro de Nintendo Switch, DualSense, mandos de Xbox, Steam Controller u otros mandos USB compatibles. En Windows también puedes emparejar el mando Pro de Wii U y el Wii Remote Plus.
- Alterna entre la vista en primera y en tercera persona para cada jugador.
- Corre en los circuitos de CTGP Deluxe en la versión 4.0.1. Desactiva CTGP para jugar en línea.
- Explora GameBanana e instala mods de RomFS. Para los pilotos y las piezas compatibles, elige **Usar como → Variante**. Podrás seguir eligiendo el original, igual que al escoger el color de Yoshi.

## Primeros pasos

### Requisitos

- Una GPU y un controlador compatibles con **Vulkan 1.3 o posterior**. En Windows también necesitas WebView2.
- Unos **28 GiB libres**, además del espacio para las herramientas y la caché.
- Conexión a internet para las descargas iniciales.

### Compilar el juego

1. Abre **Instalar → Archivos del juego**. En **Paquetes del juego**, elige el juego base y la **actualización 4.0.1** en formato NSP o NSZ, además del archivo `prod.keys` de tu consola. Si ya has extraído el juego con la actualización aplicada, elige [Carpeta ya extraída](docs/es/GUIDE.md#preparar-el-juego).
2. Elige **Preparar juego**. El launcher descarga las herramientas y compila el juego en tu PC. La primera compilación puede tardar. Si se interrumpe, **Reintentar** aprovecha los pasos completados.

### Iniciar tu primera carrera

1. En **Perfil Mii**, [crea un Mii o importa un archivo `.charinfo`](docs/es/GUIDE.md#mii). Espera a que termine la preparación del perfil.
2. Para jugar sin una cuenta en la versión 0.9.0, abre **Jugar**, haz clic en la flecha junto a **Iniciar juego** y elige **Iniciar sin conexión**.

## Juega con amigos

- **Pantalla dividida** — Elige **Multijugador** en el juego y [asigna los mandos](docs/es/GUIDE.md#pantalla-dividida) cuando se te indique. Para jugar con 5 a 8 personas, activa primero [Pantalla dividida local para 5–8 jugadores](docs/es/GUIDE.md#pantalla-dividida) en **Configuración → Configuración del juego → Experimental**, guarda los cambios y reinicia el juego.
- **En línea** — En **Jugar**, elige [Infinity](docs/es/GUIDE.md#infinity) o [Rustendo](docs/es/GUIDE.md#rustendo) (experimental) y pulsa **Iniciar juego**. Inicia sesión si se te solicita. Cuando se abra el juego, elige el modo en línea. También puedes configurar tu cuenta en la pestaña **En línea** del launcher.
- **Steam o LAN** — Abre **En línea → Steam** para invitar a tus amigos. La [guía de salas](docs/es/GUIDE.md#steam-o-lan) explica cómo acceder al modo LAN en el juego.

## Personaliza el juego

| Quiero… | Dónde encontrarlo |
| --- | --- |
| [Importar una partida guardada](docs/es/GUIDE.md#partidas-y-copias-de-seguridad) | Jugar → Partidas guardadas → Importar partida guardada |
| [Ajustar los gráficos](docs/en/GUIDE.md#graphics), el sonido o los controles | [F1 → Ajustes](docs/en/GUIDE.md#in-game-menu-and-settings) en el juego |
| Elegir el tamaño inicial de la ventana (versiones de desarrollo) | Configuración → Configuración del juego → Imagen → Tamaño de la ventana |
| Añadir [Booster Course Pass](docs/es/GUIDE.md#booster-course-pass), [CTGP Deluxe](docs/en/GUIDE.md#ctgp-deluxe-course-pack) o [mods](docs/es/GUIDE.md#mods) | Jugar → Contenido adicional |
| Cambiar [Discord Rich Presence](docs/es/GUIDE.md#discord-rich-presence) (activo por defecto) | Configuración → Configuración del launcher |

<details>
<summary><strong>¿Qué cambia en la versión 0.9.0?</strong></summary>

- En **Mods RomFS → Explorar GameBanana** puedes buscar e instalar mods en ZIP, RAR y 7Z. Elige [Usar como → Variante](docs/es/GUIDE.md#mods) para conservar el piloto o la pieza original junto al mod. En el juego, selecciona al piloto o pulsa **X** sobre la pieza. Los demás equipos ven el original. Las variantes admiten hasta cuatro jugadores locales. Para usarlas, desactiva CTGP y el modo de 5 a 8 jugadores.
- La **pantalla dividida** adapta el trabajo gráfico al número de jugadores. La [corrección del modo VS para 5 a 8 jugadores](docs/en/log/controllers.md) evita un cierre inesperado al salir tras cambiar de circuito. Completa la actualización de la compilación para aplicarla.
- Para jugar sin abrir Spacewar, desactiva **Integración con Steam** en **Configuración → Configuración del launcher** y reinicia el launcher. En Linux, el acceso directo de un juego ajeno a Steam conserva su propio ID con la integración desactivada.

</details>

## ¿Necesitas ayuda?

Consulta la [guía rápida en español](docs/es/GUIDE.md) y la [solución de problemas](docs/es/GUIDE.md#solución-de-problemas) o entra en [Discord](https://discord.gg/Ge6uuhhd7s). El proyecto está en pruebas públicas. Entre los [problemas conocidos (en inglés)](docs/en/STATUS.md#open-items) están los tirones al usar por primera vez ciertos sombreadores y el aumento del consumo de memoria de vídeo entre circuitos.

**Si el juego se bloquea, déjalo abierto.** Elige **Soporte → Crear informe** en el launcher. Comprueba si el ZIP contiene datos personales o capturas de pantalla que prefieras mantener en privado. [Informa del problema](https://github.com/Vnnc1/MK8-online/issues/new) con los pasos para reproducirlo y adjunta el informe revisado. [Cómo registrar un problema recurrente con F10](docs/es/GUIDE.md#enviar-un-informe)

Para investigar tirones en Windows, elige **Soporte → Modo de depuración → Rendimiento**. Indica el circuito y si la pausa ocurrió durante la carga o la carrera.

## Cómo contribuir

[Compilar el proyecto o enviar un cambio](docs/es/CONTRIBUTING.md) · [Hoja de ruta](docs/en/ROADMAP.md) · [Apoyar el proyecto en Ko-fi](https://ko-fi.com/vnnic)

## Créditos y licencia

[**RatOne**](https://github.com/Vnnc1) creó y mantiene MK8-online. El proyecto se basa en SMM2Recomp (GPLv3) y LASRecomp (MIT). El editor de Mii utiliza [FFL.js](https://github.com/ariankordi/FFL.js) (AGPL-3.0). El instalador de Windows incluye FFmpeg (LGPL 2.1). El código fuente de FFmpeg acompaña a cada versión.

La [GPL-3.0-or-later](LICENSE) cubre el código del proyecto. Los colaboradores conservan el reconocimiento y los derechos sobre sus aportaciones. Los [componentes de terceros](docs/en/THIRD_PARTY.md) mantienen sus [propias licencias](docs/licenses).

Este proyecto es independiente y no cuenta con la afiliación ni el respaldo de Nintendo o Valve. La licencia no otorga derechos sobre el código, los recursos ni las marcas de Nintendo. Mario Kart y los demás nombres pertenecen a sus respectivos titulares.

[release]: https://github.com/Vnnc1/MK8-online/releases/tag/v0.9.0
[setup]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-setup.exe
[portable]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-windows-x64-portable.zip
[appimage]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.AppImage
[tar]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.tar.gz
