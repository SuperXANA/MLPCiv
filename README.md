# Equus map installation and diagnostics

This is a small overlay for an existing **MLP Civilization is Magic / AdvCiv
1.14** installation. For ordinary map generation with an older DLL, copy only
`PrivateMaps/Equus.py` to the loaded mod's `PrivateMaps` directory and choose
Harmony. For **Age of the World**, install the paired World Fade DLL and XML
listed below before starting BtS, even if you plan to select Harmony. Preserve
the rest of the mod and its other map scripts.

## One script, two worlds

`Equus.py` now holds two atlases. The **Alternative Universe Expansions** map
option in Custom Game chooses between them:

| Choice | World | Grid |
| --- | --- | --- |
| Equestria "Known World" (default) | The regional atlas of Equestria, Griffonstone, the Dragon Coast and the Storm Realm from [`02add351`](https://github.com/SuperXANA/MLPCiv/commit/02add3513c2e5a96d3093fbd1a3b0f9696212f83), now with the Trottingham strait that makes them three continents | Portrait, as before |
| Equestria "Expanded" | The whole of "Equestria... and Beyond": Equestria with Amarezonia, Ponyland, the Fields of Forever, Antleria, Zebrica, Abyssinia, the Dragon Lands, Horsetrailia and Agarica | Landscape; Huge is the mod's own 120 x 84 |

The option is the third row of the script's `CvMapOptions` table, so World Wrap
and Atlas variation keep their positions and defaults. A game whose stored
options have no third entry is a Known World game.

## Custom Game option slots

| Script index (zero-based) | Custom Game row | Default for a new game |
| --- | --- | --- |
| 0 | World Wrap | Flat |
| 1 | Atlas variation | Standard |
| 2 | Alternative Universe Expansions | Equestria "Known World" |
| 3 | Age of the World | Harmony (no magical climate) |
| 4 | Landmass engine | HintedWorld fractal |

Age of the World and Landmass engine are independent. Without a stored age
slot the script uses Harmony. Without a valid stored engine choice it uses
Painted atlas, preserving the engine used by the Age of the World branch.
The older HintedWorld-only branch used slot 3 for its engine. Its saved option
values are not migrated by this script. When switching from that branch,
restart BtS and choose the age and engine explicitly in a fresh Custom Game.

## Two landmass engines

The fifth map option, **Landmass engine**, chooses what draws the coasts and
the relief. Both engines read the same atlas tables; terrain, forests, climates
and the straits and causeways use shared code.

| Choice | What draws the land |
| --- | --- |
| HintedWorld fractal (default in a new Custom Game) | The game's own fractal generator, handed the atlas as a lattice of hints through `CvMapGeneratorUtil.HintedWorld`, the way Pangaea's Solid shoreline uses it |
| Painted atlas | The engine that was verified in the game, untouched: every plot is read straight off the shore tables |

The playtester generated both worlds at Huge size and Standard variation on
`PyEquusHintedWorld` (reported November 29, 2026). That test predates the
five-option integration. The offline harness runs against AdvCiv 1.14's
`CvMapGeneratorUtil.py` and a port of its `CvFractal.cpp`. See the
[runtime checklist](docs/Equus_Runtime_Verification.md#the-hintedworld-engine-runtime-checklist)
for what still needs a game test.

![Both worlds at Huge under each engine, from the test harness](docs/equus_hinted_preview.png)

* **A hint is a pinned height, not a tile.** `CvFractal` builds its height map
  by midpoint displacement from a coarse lattice of points. `fracInitHints()`
  takes that lattice from the script: one byte per point. The generator is free
  only *between* the points, where it adds up to 64, then 32, then 16. The
  lattice has a power of two of intervals each way, so "smaller and smaller
  blocks" means halving the spacing, down to one hint every plot or two.
* **Two lattices are read off the atlas.** The *coast* lattice holds, for each
  point, the share of its cell that the shore tables cover (0 open sea, 255
  inland); the coastline forms where those hints cross the waterline, and the
  dice move it by less than one lattice spacing. The *relief* lattice holds
  the crest of the nearest painted range and feeds the hills fractal, so the
  Crystal Mountains and Canterlot stand where the picture has them. How much of
  the land is hills and peaks is worked out from the picture; the fractal only
  chooses which plots.
* **Atlas variation is the size of the blocks.** Subtle uses the finest
  lattice the map allows, Standard halves it and Lively halves it again,
  wherever the map can afford that. The classic smooth warp is kept too.

  | Lattice intervals (east-west x north-south) | Duel | Tiny | Small | Standard | Large | Huge | XXL |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Known World, Subtle | 16x16 | 32x32 | 32x32 | 32x32 | 32x32 | 64x64 | 64x64 |
  | Known World, Standard | 16x16 | 16x16 | 16x16 | 16x16 | 16x16 | 32x32 | 32x32 |
  | Known World, Lively | 16x16 | 16x16 | 16x16 | 16x16 | 16x16 | 16x16 | 16x16 |
  | Expanded, Subtle | 16x16 | 32x16 | 32x32 | 64x32 | 64x32 | 64x64 | 64x64 |
  | Expanded, Standard and Lively | 16x16 | 32x16 | 32x32 | 32x16 | 32x16 | 32x32 | 32x32 |

  The Expanded world never goes below 32 intervals along its longer side:
  measured over some hundreds of maps, a coarser lattice drowns Manehattan,
  Klugetown and the Lost Lagoon on its smaller sizes.
* **One-plot features are laid over the fractal.** A fractal cannot promise
  anything a plot wide, so the sea lanes, causeways, land links, island cores,
  lakes, basins and passes come from the same tables as before, after the
  fractal has answered. On a halved lattice each lane and causeway plot also
  pins the hint nearest to it, so that the fractal itself keeps the sea open or
  the ground solid there.
* **Sea level** moves the waterline as on a stock map: Low bares about eight
  points of the map and High drowns about six. That is what the painted
  Expanded world does already; the painted Known World moves about two.
* **World wrap.** The fractal knits a wrapping map's opposite edges together
  over the last lattice interval, where the painted atlas simply butts them.
  The Known World loses a little of its northern rim to that on a Toroid.

To compare the engines without launching the game:

```sh
python3 tests/preview_equus.py --world 0 --size 5 --seed 7 --engine 0
python3 tests/preview_equus.py --world 0 --size 5 --seed 7 --engine 1
```

The dials are at the head of the engine's block in `Equus.py`:
`_HINT_COARSER` (halvings for Subtle, Standard and Lively; `(0, 0, 0)` keeps
every setting on the finest lattice), `_HINT_SPACING`, each world's `fewest`,
and the three `_RELIEF_` numbers.

## The Known World's three continents

The original script ran land across the whole top of the map, so Equestria and
Griffonstone were one continent. The official map has water there, and this
revision follows it: a sea lies behind the Yaket Range, between Mount Everhoof
and Bug Bear Territory, where the picture has its horizon, a rim of far peaks
and then sky; and from it the **Trottingham strait** runs south past Bug Bear
Territory, under the railway bridge, into the bay at Trottingham. Equestria, Griffonstone (with Bug
Bear Territory) and the Dragon lands are now three continents, of about 79%,
12% and 7% of the land. The Griffish Isles, in the strait's mouth, are an
island as the picture draws them.

![Host-harness rendering of the Known World at Huge](docs/equus_known_preview.png)

* The strait is a table of **water** in the usual triples,
  `_TROTTINGHAM_STRAIT`: `(distance south, west bank, east bank)`. It is as
  narrow as the picture paints it: one plot at the bridge at low and normal
  sea level. `_TROTTINGHAM_LANES` keeps a one-plot lane open through it at
  every map size and sea level.
* Its plots are turned to ocean after the original plot pass has run, and no
  random number is drawn for it. Everywhere else the script lays out the same
  plot types and terrain as the map that was verified in the game. (In the
  game itself, rivers, forests, resources and starting positions will still
  differ from before for a given seed: the game places those afterwards, and
  it is now working with three continents.) The banks therefore do not wander
  with Atlas variation; they do follow the sea level.
* `KNOWN_BRIDGE_IS_LAND = True` lays a one-plot causeway of flat land along
  the railway, as the Expanded world does by default: armies can cross, ships
  cannot pass, and the sea north of it is closed to ships from the Celestial
  Sea.
* Emptying `_TROTTINGHAM_STRAIT` gives the map exactly as it was, land bridge
  and all. The checks below compare that with the verified original draw for
  draw.
* With the Cylinder or Toroid wrap, the west and east edges of a regional map
  meet, and Equestria touches Griffonstone again across that seam. Three
  continents is a property of the default Flat wrap.

![Host-harness rendering of the Expanded world at Huge](docs/equus_expanded_preview.png)

The picture above is drawn by the test harness, not by the game. In
Civilization IV the playtester has generated and auto-played the Expanded
world with its Celestial Sea widened (reported November 28, 2026); see the
[runtime evidence](docs/Equus_Runtime_Verification.md). **The later additions (the Climate option in both worlds, the wider Inland Sea
and the two rims, and the Known World's Trottingham strait) have not yet been
seen in the game under the painted atlas.** The HintedWorld engine, which reads
the same tables, has drawn both worlds of this revision there (November 29).

## Climate and sea level

Both worlds answer the game's own **Climate** and **Sea Level** settings in
Custom Game. (The Climate setting was hidden before this revision; BtS reads a
script's settings when it starts, so restart the game after installing.)

* **Sea level** moves every coast: Low bares about a plot more land along each
  shore, High drowns about as much. It did this already.
* **Climate** moves the edge of each painted region. An atlas has no latitude
  belts to slide, so the Bone Dry Desert stays where the picture puts it and
  *swells* under Arid; under Cold every frost line creeps outward, the pack
  ice thickens and the jungles draw in; Tropical melts the snowfields to half
  and spreads the jungles; Rocky thickens the ranges that exist, without ever
  closing a pass. The Crystal Empire's valley stays green in every climate.
  Coasts never move with the climate, and Temperate is the atlas exactly as
  painted.

![Both worlds under each climate](docs/equus_climates_preview.png)

How far each edge moves is worked out from the game's `CIV4ClimateInfo.xml`,
measured against its Temperate entry (AdvCiv 1.14 ships none of its own, so the
stock BtS file applies). A climate that a mod adds to that XML therefore works
here without touching the script. The formulas and the resulting distances are
tabulated above `_Climate` in `Equus.py`.

## Age of the World: magical climates

The fourth map option, **Age of the World**, can lay a magical climate over
either world with either landmass engine. It is a *temporary* layer. The atlas,
the game's Climate and Sea Level settings, and the starting positions are all
worked out first. They decide the map that the age fades into.

| Choice | What the land looks like | What sets the pace |
| --- | --- | --- |
| Harmony (default) | The map as generated | |
| Windigo Winter | Snow, then Tundra, then the real terrain. Jungle thins to forest; flood plains and oases freeze over | Wars slow the thaw, peace speeds it |
| Daybreaker's Noon | Desert, then Plains, then the real terrain. Forests burn; jungle dries to forest, then burns | The heat lingers while one civilization leads the rest in score |
| Everfree Overgrowth | The ground stays; woods spring up on open land and thicken to jungle, then recede | Nothing: the pace is rolled afresh every turn |
| Random | One of the four above, Harmony included, rolled with the map's dice | |

* The age recedes outward from the starting plots. The land around a capital
  starts one step milder (Tundra, not Snow) and is back first, after about ten
  turns; the farthest land takes about a hundred turns on Normal speed.
* Hovering over a plot shows what it turns into next, in how many turns, what
  it really is underneath, and the pace at which the age is fading right now.
* Water is never changed.
* Founding a city, chopping a wood or editing a plot in the WorldBuilder is
  final: the age does not bring back what the game has removed.

**Install World Fade as a set.** Use the
[verified Release DLL](https://github.com/SuperXANA/AdvCiv/actions/runs/47260568595/artifacts/15806627885)
from [AdvCiv commit `9df8ecae`](https://github.com/SuperXANA/AdvCiv/commit/9df8ecae4eb541162a90550e88620e824fe5187c)
as the mod's `Assets/CvGameCoreDLL.dll`. The
[Debug DLL and symbols](https://github.com/SuperXANA/AdvCiv/actions/runs/47260568595/artifacts/15807682944)
are also available. Copy `PrivateMaps/Equus.py` and these three files to the
same relative paths in the mod:

- `Assets/XML/Terrain/CIV4PlotChangeAxisInfos.xml`
- `Assets/XML/Terrain/CIV4PlotChangeAxisSchema.xml`
- `Assets/XML/Text/CIV4GameText_WorldFade.xml`

The first two supply the axis table and its schema. The World Fade DLL loads
the table at startup, before a map option can take effect. Harmony bypasses the
temporary effect but does not bypass XML loading. The third file supplies the
plot-help text. With an older DLL, no startup callback is registered for the
age, so the option may appear but cannot change the land.

The [install manifest](docs/Equus_World_Fade_Install.json) records exact
source commits, artifact links, and SHA-256 hashes of the paired files.

The look and the timing of each age are in `CIV4PlotChangeAxisInfos.xml`,
whose header comment explains every number. In the script,
`WORLD_AGE_TURNS_PERCENT` scales all stage lengths at once (50 halves an age,
200 doubles it), and the comment above `AGE_HARMONY` says how to add an age.

**The ages have not yet been verified in Civilization IV.** Both MSVC 7.1
configurations passed, with zero warnings or errors in the inspected MSBuild
logs. The host fixture covers DLL staging logic and `tests/check_equus.py`
covers the map callback. Use the
[runtime checklist](docs/Equus_Runtime_Verification.md#december-3-2026-the-age-of-the-world-option-not-yet-seen-in-the-game)
to check XML loading, staging, and save/reload with the actual game. The
combined five-option script has not yet been playtested.

## Reading and editing the atlas tables

Every number in the atlas tables is a fraction of the reference picture: `x`
from its west edge, `v` from its **north** edge. The Known World measures the
official map of Equestria; the Expanded tables (all named `_X_...`) measure the
map area of the larger picture, inside its ornate frame.

* **Shores** are triples of `(distance south, west shore, east shore)`. To
  widen the Celestial Sea beside Manehattan in the Expanded world, find the
  triples near `v = .21` in `_X_EQUESTRIA` and pull their east shore west. One
  table holds one stretch of land per latitude, so a landmass whose coast folds
  back is a main table plus named *arms* laid over it (`# Luna Bay's western
  arm`, `# Yucatan Ponynsula and the Changeling Kingdom`). Tables may overlap.
* **Isles, lakes, basins, passes and biomes** are ovals: center `x`, center `v`,
  then the two radii. Each carries the place name as a comment.
* **Ranges** are a half-width, a crest strength, and a path of `(x, v)` points.
* **Sea lanes** (`_X_STRAITS`) and **land links** (`_X_LAND_LINKS`) are paths
  that stay water, or stay walkable, at every map size. They are what keeps
  Equestria, Ponyland and Zebrica apart, and Horsetrailia attached, when the
  world is squeezed onto a Duel grid.
* **Sea room** (`_X_SEA_ROOM`) widens a sea beyond what the picture draws, by
  moving its two shores straight apart from a line and squeezing the land
  behind them a little. The line may run any way and may bend. There are four
  rows: the Celestial Sea; the Great Inland Sea and the channel that runs on
  from it between Zebrica and Horsetrailia; and one down each edge of the map,
  which pushes the land in from that rim. A row's first number is the sea
  added on **each** side of its line, as a fraction of the map's width:
  `.0085` is one plot on a Huge map, `.017` is two, and the defaults (`.015`,
  `.013` at the rims) are a plot and a half to two. `0` gives that sea exactly
  as drawn. Expanded world only.
* `EXPANDED_BRIDGES_ARE_LAND` decides what Trottingham Bridge and the
  Griffonstone rail trestle become, since Civ has no bridges: `True` (default)
  lays a one-plot causeway that armies can cross; `False` leaves a strait.

To see an edit without launching the game:

```sh
python3 tests/preview_equus.py --world 1 --size 5 --seed 7 --climate 4
```

`--climate` takes 0 Temperate, 1 Tropical, 2 Arid, 3 Rocky or 4 Cold.

## Diagnostics

Optional diagnostics are disabled by default. Set `EQUUS_DIAGNOSTICS = True`
in the installed script and `LoggingEnabled = 1` in the active Windows BtS
profile's `CivilizationIV.ini`, then restart the game. Look for `[Equus]`
records in `PythonDbg.log` and errors/tracebacks in `PythonErr.log` under that
profile's `Logs` directory. Diagnostics report stage boundaries, options, grid
dimensions, array sizes, plot/terrain counts, and feature counts through the
native Python streams. They draw no random numbers and never replace a
generation exception with a successful result.

See [installation and runtime verification](docs/Equus_Runtime_Verification.md)
for the complete procedure, expected dimensions, log locations, geographic
checks, and fresh-game save/reload tests. See
[source validation](docs/Equus_Source_Validation.md) for measured checks and
their limits.

## Checks

Run the focused checks from this branch's root:

```sh
python3 tests/check_equus.py
/path/to/python2.4 tests/check_python24.py
EQUUS_PYTHON24=/path/to/python2.4 python3 tests/check_equus.py
```

The first command uses Python 3 host test doubles. The second must be run with
an actual Python 2.4 interpreter; the game script itself requires no Python 3
tools or third-party dependencies. For the HintedWorld engine both run
`tests/fixtures/CvMapGeneratorUtil_advc114.py`, which is AdvCiv 1.14's
`Assets/Python/CvMapGeneratorUtil.py` byte for byte, with
`tests/civ_fractal.py`, a port of its `CvFractal.cpp`, standing in for the
game's `CyFractal`. The third also asks that interpreter for a
checksum of each map and compares it with the Python 3 run, so that the two
cannot disagree about a single plot. `tests/fixtures/Equus_02add351.py` is the
pinned, uninstrumented Known World source for equivalence checks, not an
installable map.
