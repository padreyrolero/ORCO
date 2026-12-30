# O.R.C.O. — Organizador Rolero de Campañas OSR

Una sola herramienta para preparar y dirigir campañas OSR, pensada para **AD&D 2.ª edición** y sus mundos. Se
instala en tu ordenador y se usa desde el navegador, también desde la tablet o el móvil.

- **Campaña:** tus notas en Markdown, con vista enriquecida, enlaces `[[así]]`, búsqueda, plantillas y cajas de aviso.
  Lee y escribe los mismos ficheros que Obsidian, así que puedes usar tu vault tal cual (o ninguno).
- **Mapa:** mapas de hexágonos con regiones anidadas, niebla, ríos y caminos, fichas de hex, grupos de exploración,
  viaje día a día, clima y tablas de encuentros. Los encuentros pasan a la Mesa con un clic.
- **Mesa:** iniciativa con PG, grimorio, pizarra, música ambiente, antorcha, tiradas compartidas y fichas de personaje.
- **Pantalla de jugadores:** para la tele o un segundo monitor. Proyecta el mapa con su niebla, imágenes, tarjetas y
  notas de la campaña.
- **Relaciones:** PJ, PNJ y facciones como hexágonos unidos por sus relaciones, sacadas de las notas.
- **Sistema de juego:** cada mundo define el suyo (características, tablas de referencia, campos que se calculan solos y
  fichas), o usa uno de serie.
- **Jugadores en el móvil:** entran con un QR por la Wi-Fi de la mesa, con su ficha, sus tiradas y el chat. Todo funciona
  **sin internet**.

Tiene tema **claro**, **oscuro** y **tomo antiguo**.

## Sistemas

AD&D 2.ª edición (el sistema con reglas y ficha automatizadas). El resto de juegos OSR se pueden llevar a la mesa con
las herramientas genéricas (iniciativa, mapa, campaña), sin automatizar las reglas.

## Empezar

Necesitas **Python 3.10 o superior**.

```bash
./install.sh   # Windows: install.bat
./run.sh       # Windows: run.bat
```

Sin configurar nada arranca con un **ejemplo**: el mundo de Aethelgard (mapa, fichas, encuentros y bestiario) y una
campaña de muestra, «El vado de las sales». Los pasos para probarlo y para usar tus propios datos están en
[`INSTALAR.md`](INSTALAR.md); cómo se usa cada pantalla, en el [manual](MANUAL.md).

## Lo que no viene incluido

- **Grimorio:** monstruos, conjuros y reglas son texto de manuales con derechos de autor, así que no se incluyen. Se
  añaden como Markdown en `Grimorios/<sistema>/` de tu carpeta de trabajo (formato en [`contributing.md`](contributing.md)).
  El ejemplo trae su propio bestiario.
- **Asistente con IA** (preguntas a tus manuales en PDF): opcional, con `./install.sh --ia` y
  [Ollama](https://ollama.com) o una clave de Claude.

## Origen

O.R.C.O. nace de juntar en un solo paquete la *Pantalla digital de máster* (la Mesa) y *Hexmapa* (el Mapa) de
[Padre y Rolero](https://padreyrolero.es).

## Licencias y contenido de terceros

- **Código:** [MIT](LICENSE).
- **Aethelgard (carpeta `ejemplo/`):** mundo, mapa, fichas, encuentros y criaturas originales de Padre y Rolero, incluidos para probar O.R.C.O.
- **Tablas d30 (carpeta `d30/`):** traducción al castellano de contenido abierto del *d30 Sandbox Companion* y el *d30 DM Companion*
  (Richard J. LeBlanc Jr. / New Big Dragon Games Unlimited), bajo la Open Game License 1.0a. Texto de la licencia y avisos de copyright en
  [`d30/ogl.html`](d30/ogl.html).
- **Reglas y bestiario de AD&D 2.ª edición:** **no se incluyen**, porque proceden de manuales con derechos de autor. El repositorio trae
  tablas y criaturas de ejemplo inventadas (`sistemas/AD&D 2e/Tablas de referencia/`, `ejemplo/.../Bestiario/bestiario_PLANTILLA.json`). Cada usuario puede
  cargar las suyas: mira `datos_locales/LEEME.md` y `ejemplo/.../Bestiario/LEEME.md`.
