# O.R.C.O. — Organizador Rolero de Campañas OSR

Una sola herramienta para llevar una campaña OSR: **Campaña** (tus notas en Markdown, compatibles con Obsidian),
**Mapa** (mapas de hexes con niebla, grupos, viaje, clima y encuentros), **Mesa** (iniciativa, grimorio, multimedia)
y **Pantalla** de jugadores para la tele o un segundo monitor.

## Instalar

Necesitas **Python 3.10 o superior**. En un Mac, el Python que trae el sistema suele ser más antiguo: instala uno reciente
(desde python.org o con `brew install python`) antes de ejecutar `./install.sh`.

- **Linux o Mac:** `./install.sh` y luego `./run.sh`
- **Windows:** `install.bat` y luego `run.bat`

Se abre el navegador en `http://127.0.0.1:5001/intro` (un vídeo de presentación de unos 10 segundos; se salta con **Esc** y se puede
desactivar con «No volver a mostrar»; para verlo otra vez, `/intro?forzar=1`) y después pasa a `/master`. La pantalla de jugadores está en `/player/screen`; ábrela en
la tele o en un segundo monitor.

## Jugadores en el móvil

Los jugadores entran desde su móvil por la **Wi-Fi** de la mesa, sin internet. Al arrancar, la consola enseña la dirección
(`http://192.168.x.x:5001/view/ficha`), y la página **Jugadores** (en la barra, en la Mesa y en la pantalla de mundos) tiene los
**códigos QR** de la ficha del jugador, la pantalla de la tele y el mapa de jugadores. **Proyectar en la pantalla** pone el QR
en la tele para que lo escaneen todos.

- Todos en la **misma Wi-Fi** que el ordenador; las redes de invitados suelen aislar los aparatos.
- La primera vez, Windows y Mac preguntan si Python puede recibir conexiones: acepta. En Linux con `ufw`: `sudo ufw allow 5001/tcp`.
- Con **Tailscale** también sale su dirección, para jugar desde fuera de casa.

## Mundos

Tras la intro aparece la **pantalla de mundos**. Un mundo es una carpeta con su propio mapa, sus tablas de encuentros, su bestiario y
sus campañas; todos viven dentro de la carpeta madre (`ORCO_CAMPANAS` en `.env`, por defecto `ejemplo/Partidas`).

- **Entrar** abre la Mesa con ese mundo; **Mapa** abre directamente su mapa.
- **＋ Nuevo mundo** crea la carpeta con su estructura y un primer mapa en blanco (tamaño, escala y terreno a tu gusto), y se abre
  para dibujarlo. Cada mundo guarda su sistema de juego en `MUNDO.md`.
- Cualquier carpeta de dentro que tenga `Mapas/<nombre>-hex.json` se reconoce como mundo, así que puedes traer los tuyos copiando su carpeta.
- **Campañas:** el botón **Campañas** de cada tarjeta lista las campañas del mundo (con sus grupos y su fecha) y crea otras. Varias
  campañas pueden compartir mundo: cada una lleva su propio grupo en el mapa, su fecha y su diario. Una campaña es un `CAMPANA.md`; es de un
  mundo si está dentro de su carpeta (normalmente en `Campañas/`) o si declara `mundo: Nombre` en su cabecera, aunque esté en otro sitio.
- **Calendario:** cada mundo tiene el suyo en `Calendario.json`. Se edita en el Mapa, panel **Viaje** → **Calendario…**: meses con sus
  días, su mes real equivalente (el clima del d30 se tira por ese mes) y su estación; los días de la semana; y el cielo, con lunas (ciclo y
  fase) y soles. Hay plantillas del calendario común y del de Aethelgard. La fecha de cada campaña lleva día, mes y año; un mundo sin
  calendario usa el común.
- **Sistema de juego:** cada mundo lleva su propia copia en `Sistema/sistema.yaml` (dados, iniciativa, nombres como PG o CA y los
  campos de la ficha). Se crea sola, copiando el de la biblioteca: los de serie están en `sistemas/` y los tuyos puedes guardarlos
  en `<tus mundos>/Sistemas/`. Cambiar la copia de un mundo no afecta a los demás; en la carpeta hay un `LEEME.md` con el formato.
  Se edita en **Sistema** (en la barra): dados, iniciativa, nombres y los campos de cada tipo de ficha. Si renombras un campo, se
  renombra también en las fichas del mundo; si lo quitas, sus datos se quedan en las fichas.
  En **Sistema → Biblioteca** guardas el sistema del mundo para reutilizarlo, traes otro a este mundo, duplicas uno de serie para
  hacer tu versión (sigue sus mismas reglas) y lo exportas o importas en `.zip` para pasárselo a otra persona. Al crear un mundo
  eliges con qué sistema de la biblioteca empieza, o **Diseñar uno nuevo** a partir de una base («En blanco», «OSR mínimo», AD&D 2e
  o uno tuyo): el mundo nace con su copia y se abre el editor. La biblioteca también está en la pantalla de mundos, en
  **Sistemas de juego**: los tuyos se editan ahí directamente; los de serie se ven y se duplican.
- **Fichas:** cada PJ, PNJ y criatura es **un `.md`** con su nombre (`PJ/Thorin.md`, `Bestiario/Lobo huargo.md`), con los campos que
  marca el sistema del mundo en el frontmatter y las tablas (armas, equipo…) en el cuerpo. Se editan en O.R.C.O. o en Obsidian. Un
  bestiario antiguo en `bestiario_es.json` se pasa solo a fichas la primera vez; para Foundry, el JSON se descarga en
  `/api/mundos/bestiario-foundry.json`.
  Los PNJ que guardas desde el generador de la Mesa también son fichas, en `PNJ/`.
- El módulo Campaña (las notas) trabaja sobre la carpeta del mundo activo.
- Para volver a la pantalla de mundos, pulsa el nombre del mundo (🌍) arriba en la Mesa, o el nombre junto a «Mapa».

## Primer arranque: el ejemplo de Aethelgard

Sin configurar nada, O.R.C.O. arranca con **datos de ejemplo** (carpeta `ejemplo/`):

- **Mapa:** el continente de Aethelgard y El Gris, con el grupo de ejemplo en Saloburgo.
- **Campaña:** «El vado de las sales», dentro del mundo (botón **Campañas** de su tarjeta; las notas, en el módulo Campaña).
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
- **Grimorio:** los monstruos, conjuros y reglas van en `resources/<sistema>/` como Markdown. No se incluyen, porque
  son texto de manuales con derechos; consulta `contributing.md` para el formato.
- **Tablas d30** (rasgos naturales, lugares, clima): vienen incluidas en la carpeta `d30/`, traducidas del contenido abierto del
  *d30 Sandbox Companion* y el *d30 DM Companion* (licencia OGL 1.0a, texto y avisos en `d30/ogl.html`). Para usar otra copia, indica su
  carpeta en `D30_DIR`.

## Temas

Arriba a la derecha (o junto a «Campaña · Mapa» en la Mesa) se elige **Claro**, **Oscuro**, **Automático** (el del
sistema) o **Tomo antiguo**, el tema clásico de AD&D.
