# O.R.C.O. — Organizador Rolero de Campañas OSR

Una sola herramienta para llevar una campaña OSR: **Campaña** (tus notas en Markdown, compatibles con Obsidian),
**Mapa** (mapas de hexes con niebla, grupos, viaje, clima y encuentros), **Mesa** (iniciativa, grimorio, multimedia)
y **Pantalla** de jugadores para la tele o un segundo monitor.

## Instalar

Necesitas **Python 3.10 o superior** (`python3 --version` en la terminal lo dice). En un Mac, el Python que trae el sistema suele
ser más antiguo: instala uno reciente (desde python.org o con `brew install python`) antes de ejecutar `./install.sh`.

**1. Descargar O.R.C.O.** Con git (recomendado: así se actualiza con una orden):

```bash
git clone https://github.com/padreyrolero/ORCO.git
cd ORCO
```

En un Mac sin git, la primera vez te ofrece instalar las «herramientas de línea de comandos»: acepta. Sin git, también vale
descargar el `.zip` desde la página del repositorio (botón **Code → Download ZIP**) y descomprimirlo.

**2. Instalar y arrancar** (dentro de la carpeta de O.R.C.O.; la instalación necesita internet, el uso no):

- **Linux o Mac:** `./install.sh` y luego `./run.sh`
- **Windows:** `install.bat` y luego `run.bat`

**Actualizar** a la última versión: `git pull` dentro de la carpeta y vuelve a arrancar con `./run.sh` (o `run.bat`), que instala
lo que haga falta.

O.R.C.O. funciona **sin internet**: lleva dentro sus fuentes de letra y todo lo que necesita. Solo los vídeos y audios de
YouTube y el asistente con IA de la API de Claude necesitan conexión.

Cuando el servidor está listo se abre el navegador en `http://127.0.0.1:5001/intro` (un vídeo de presentación de unos 10 segundos; se salta con **Esc** y se puede
desactivar con «No volver a mostrar»; para verlo otra vez, `/intro?forzar=1`) y después pasa a `/master`. La pantalla de jugadores está en `/player/screen`; ábrela en
la tele o en un segundo monitor.

## Jugadores en el móvil

Los jugadores entran desde su móvil por la **Wi-Fi** de la mesa, sin internet. Al arrancar, la consola enseña la dirección
(`http://192.168.x.x:5001/view/ficha`), y la página **Jugadores** (en la barra, en la Mesa y en la pantalla de mundos) tiene los
**códigos QR** de la ficha del jugador, la pantalla de la tele y el mapa de jugadores. **Proyectar en la pantalla** pone el QR
en la tele para que lo escaneen todos.

- **Sin QR:** en la misma Wi-Fi también vale `http://orco.local:5001/view/ficha?elegir=1` (iPhone, iPad, Mac y Windows lo entienden;
  muchos Android no, y con ellos mejor el QR). Si en la red hay otro O.R.C.O., el segundo será `orco-2.local`; el nombre se cambia con
  `ORCO_NOMBRE_LOCAL` en el `.env` («no» para no anunciarlo).
- Todos en la **misma Wi-Fi** que el ordenador; las redes de invitados suelen aislar los aparatos.
- La primera vez, Windows y Mac preguntan si Python puede recibir conexiones: acepta. En Linux con `ufw`: `sudo ufw allow 5001/tcp`.
- Con **Tailscale** también sale su dirección, para jugar desde fuera de casa.
- **Jugar desde internet sin Tailscale:** en **Jugadores**, «Abrir a internet» da un enlace `https` (Tailscale Funnel) que no tiene
  contraseña. Por ese enlace **solo** se llega a lo de los jugadores: su ficha, la iniciativa (sus PG y su estrés), el turno, el chat,
  las tiradas, las peticiones al máster y la pantalla de jugadores. La Mesa, Campaña, Mapa, Ajustes, Mundos y el resto de lo del
  máster quedan cerrados (las páginas llevan a la ficha y la API responde 403). Ciérralo al acabar la partida.

## Mundos y uso

Tras la intro aparece la **pantalla de mundos**. Un mundo es una carpeta con su sistema de juego, su mapa, sus fichas, sus tablas y sus
campañas; todos viven dentro de tu **carpeta de trabajo** (al principio, `ORCO_CAMPANAS` del `.env` o `ejemplo/Partidas`; se cambia con
**Cambiar…** en la pantalla de mundos y se recuerda). Para traer un mundo tuyo basta con copiar su carpeta ahí.

Cómo se usa cada pantalla (Mundos, Ajustes, Mesa, Campaña, Mapa, Relaciones, Sistema, el móvil…) está en [`MANUAL.md`](MANUAL.md).

## Primer arranque: el ejemplo de Aethelgard

Sin configurar nada, O.R.C.O. arranca con **datos de ejemplo** (carpeta `ejemplo/`):

- **Mapa:** el continente de Aethelgard y El Gris, con el grupo de ejemplo en Saloburgo.
- **Campaña:** «El vado de las sales», dentro del mundo (**Ajustes → Campañas**; las notas, en el módulo Campaña).
- **Encuentros y bestiario:** las tablas de encuentros por terreno y el bestiario, para llevar encuentros a la Mesa.

Prueba esto:

1. **Mapa**, botón **Viaje**: «Clima del día» (si tienes las tablas d30) y «Tirar el día». Si sale un encuentro, «→ Mesa» lo mete en la iniciativa.
2. **Mesa**, pestaña Web: **Proyectar mapa** lo pone en la pantalla de jugadores con la niebla.
3. **Campaña**: abre `SESION_ACTUAL`, escribe y pulsa **Proyectar** para enseñarlo a los jugadores.

## Usar tus propios datos

Copia `.env.ejemplo` como `.env` y descomenta lo que necesites. Lo principal es `ORCO_CAMPANAS`, la carpeta de tus
campañas. Puede ser una carpeta de tu vault de Obsidian: O.R.C.O. lee y escribe los mismos ficheros `.md`.

Cada campaña es una carpeta con `CAMPANA.md`. Si además tiene `SESION_ACTUAL.md`, `SESION_SIGUIENTE.md`, `PJS.md` y
`PNJS.md`, salen como accesos directos.

## Opcional

- **Asistente con IA** (consultas a tus manuales en PDF): `./install.sh --ia` e instalar [Ollama](https://ollama.com).
- **Grimorio:** los monstruos, conjuros y reglas de cada sistema van en tu carpeta de trabajo, en `Grimorios/<sistema>/`, como Markdown
  (o en otra carpeta, con `ORCO_GRIMORIOS` en el `.env`). Los de los manuales no se incluyen, porque tienen derechos de autor; consulta
  `contributing.md` para el formato.
- **Tablas de referencia** (GAC0, ajustes de cada característica, habilidades de ladrón…): las de AD&D que trae O.R.C.O. son de ejemplo.
  Para usar las de tu manual sin publicarlas, ponlas en una carpeta tuya y `ORCO_TABLAS_PRIVADAS=<carpeta>` en el `.env`
  (ver `datos_locales/LEEME.md`).
- **Tablas d30** (rasgos naturales, lugares, clima): vienen incluidas en la carpeta `d30/`, traducidas del contenido abierto del
  *d30 Sandbox Companion* y el *d30 DM Companion* (licencia OGL 1.0a, texto y avisos en `d30/ogl.html`). Para usar otra copia, indica su
  carpeta en `D30_DIR`.

## Temas

Arriba a la derecha (o junto a «Campaña · Mapa» en la Mesa) se elige **Claro**, **Oscuro**, **Automático** (el del
sistema) o **Tomo antiguo**, el tema clásico de AD&D.
