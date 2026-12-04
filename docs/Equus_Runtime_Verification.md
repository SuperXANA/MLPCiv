# Equus installation and runtime verification

Prepared November 2, 2026; revised November 22, 2026 for the second atlas and
November 28, 2026 for climates, more sea room and the Known World's strait.
This version combines the World Fade age option and the HintedWorld engine.
The historical gameplay results below do not cover this combined script.

This integration preserves the regional atlas in
[`02add3513c2e5a96d3093fbd1a3b0f9696212f83`](https://github.com/SuperXANA/MLPCiv/commit/02add3513c2e5a96d3093fbd1a3b0f9696212f83)
as Equestria "Known World", and adds Equestria "Expanded", traced from the
"Equestria... and Beyond" world picture. One map option chooses between them.
`PrivateMaps/Equus.py` is the installed script. The integration branch is an
overlay for an existing MLP Civilization is Magic installation, not a complete
mod distribution.

## Install

1. Close Civilization IV: Beyond the Sword before changing Python files.
2. Find the actual mod directory used by the Windows game, such as
   `Beyond the Sword/Mods/MLP Civilization is Magic`. Confirm it contains the
   mod's existing `Assets` and `PrivateMaps` directories.
3. Copy this branch's **`PrivateMaps/Equus.py`** to
   **`<mod>/PrivateMaps/Equus.py`**. If you are keeping an older DLL, this is
   the only file needed for ordinary map generation with Harmony. If you are
   installing a World Fade DLL, also install the axis XML, schema and text
   listed in the [World Fade install manifest](Equus_World_Fade_Install.json)
   before launching BtS, including for a Harmony test. Keep the previous DLL
   and script backups outside the mod's asset and map search directories.
   Preserve other maps and assets. Do not replace the installation with this
   sparse development branch.
4. Restart BtS, load MLP Civilization is Magic, and open Single Player → Custom
   Game. Select **Equus** in the map list. Confirm these five options and
   their order. The game's own **Climate** and **Sea Level** settings should
   also be selectable. On an older DLL, selecting a non-Harmony age is not
   a World Fade test because that DLL does not call the age callback.

   | Slot (zero-based) | Option | Choices (default in bold) |
   | --- | --- | --- |
   | 0 | World Wrap | **Flat** / Cylinder / Toroid |
   | 1 | Atlas variation | Subtle / **Standard** / Lively |
   | 2 | Alternative Universe Expansions | **Equestria "Known World"** / Equestria "Expanded" |
   | 3 | Age of the World | **Harmony (no magical climate)** / Windigo Winter / Daybreaker's Noon / Everfree Overgrowth / Random |
   | 4 | Landmass engine | **HintedWorld fractal** / Painted atlas |

   The original HintedWorld-only revision stored the engine in slot 3,
   now reserved for age. Those old option values are not migrated. After
   switching scripts, choose both values explicitly in a fresh Custom Game.
   The guard for older option counts uses Harmony when slot 3 is missing
   and Painted atlas when slot 4 is absent or invalid.

The original `PyEquusMapCreation` branch and the source
`PyEquusMapCreation-ChatGPT` branch are separate from this integration. There is
one canonical installed Equus script on the integration branch; the old root
`Equus.py` location is removed there to avoid maintaining competing copies.

If Equus is absent from Custom Game, first check the loaded mod, the exact
`PrivateMaps/Equus.py` path, and that the filename is not `Equus.py.txt` or
inside an extra archive directory. Restart the game after correcting it. Check
the Python error log for an import or syntax failure before treating map
selection as verified. Preserve unrelated maps during troubleshooting.

## Enable diagnostics

Diagnostics are **off by default**. With BtS closed, change this single setting
near the top of the installed `PrivateMaps/Equus.py`:

```python
EQUUS_DIAGNOSTICS = True
```

In the **Windows account/profile running BtS**, open its active
`CivilizationIV.ini` and set:

```ini
LoggingEnabled = 1
```

For an interactive debugging session, `HidePythonExceptions = 0` also makes
Python failures visible in the game. It is not the switch that enables Equus
diagnostics. Restart BtS after changing the INI or script.

Equus uses the game's existing Python output/error streams. Normal diagnostic
records have an `[Equus]` prefix; generation exceptions retain their traceback
and are re-raised to the game rather than converted into a successful result.
The expected files are:

| File | What to inspect |
| --- | --- |
| `PythonDbg.log` | Equus stage entries/completions, chosen options, actual grid dimensions, plot and terrain summaries, and feature summary |
| `PythonErr.log` | Significant map-generation failures and their traceback; the game's normal exception reporting may repeat the same failure |

The usual BtS profile location is
`%USERPROFILE%/Documents/My Games/Beyond the Sword/Logs/`. The actual Documents
folder may be redirected, and the game may use a different profile/INI path.
Locate the logs that change when **this Windows game session** runs. The Linux
controller's home directory is not the Windows game's log location. Confirm
the native output routing on the first run instead of assuming a missing file
means that generation never ran.

The logging route follows AdvCiv's existing
[`CvUtil.RedirectDebug` and `CvUtil.RedirectError`](https://github.com/f1rpo/AdvCiv/blob/1951051b59405b7c39e9b0e6ab877eff597e0bd2/Assets/Python/CvUtil.py#L126),
which send Python stream writes to `CyPythonMgr`'s debug and error channels.
The stream setup and actual file output still need verification in the target
installation.

The script does not create a new log file, choose a custom directory, set an
RNG seed, or consume random values for diagnostics. Enabling diagnostics
adds no map option. Logs use zero-based indices, so `option[3]` is Age of the
World and `option[4]` is Landmass engine. Logging is best effort: an output
failure must not change a generated map or replace its original exception. Set `EQUUS_DIAGNOSTICS = False` and restart BtS to disable
these extra records; ordinary game exception reporting remains available.

Counts describe each script stage at the time it finishes. Plot and terrain
arrays precede subsequent DLL processing and map normalization; the feature
summary follows Equus's feature pass. They are not a promise that every count
will equal the final playable map after all game callbacks run.

## November 8, 2026 gameplay evidence

This evidence was recorded with the Known World only revision of the script,
whose map joined Equestria and Griffonstone by land across the north. The
current Known World has the Trottingham strait there instead. With that
strait's table emptied it produces the same plot, terrain and feature arrays
and the same random-number trace as that script in the offline harnesses
([source validation](Equus_Source_Validation.md)), and with the strait it
differs only in the strait's plots under the Painted atlas settings checked
there. These rows describe only the original revision. Later Expanded and
HintedWorld runs are recorded separately below.

| Runtime check | Status | Evidence and scope |
| --- | --- | --- |
| Basic in-game generation | **PASS (one documented run)** | The [screenshot](https://github.com/SuperXANA/MLPCiv/blob/fa4ef9cf62814c3ef8151d99924c87aac9b89b18/docs/equus.png) shows the Civ IV map at turn 0 (4000 BC), with a selected unit, terrain, coastline, and minimap. The [gameplay commit](https://github.com/SuperXANA/MLPCiv/commit/fa4ef9cf62814c3ef8151d99924c87aac9b89b18) identifies it as a successful Equus test. |
| First attempt and visible errors | **REPORTED** | The playtester reported that the first random game generated successfully and displayed no error messages. |
| Custom Game discovery and selection | **NOT RUN** | A separate menu check has yet to be documented. |
| Comprehensive geography and starting positions | **NOT RUN** | The screenshot captures one local view and a minimap. The atlas checklist below still needs a full review. |
| Map sizes, wrap, variation, and sea level | **NOT RUN** | The settings and seed for the pictured run were unrecorded. |
| Diagnostic callbacks and native log collection | **NOT RUN** | The installed script hash, DLL identity, diagnostic setting, and Windows Python logs were unrecorded. |
| Same-seed diagnostics on/off comparison | **NOT RUN** | The offline equivalence results are recorded in [source validation](Equus_Source_Validation.md). |
| Save/reload and subsequent turn | **NOT RUN** | A save, reload, and turn advance still need to be captured. |

## November 22, 2026 gameplay evidence: Equestria "Expanded"

Reported by the playtester for commit
[`0ccf816`](https://github.com/SuperXANA/MLPCiv/commit/0ccf8161a782cef84f34ce18dd528e7947a2f50b),
the first two-world revision, on a Windows test machine running the mod.

| Runtime check | Status | Evidence and scope |
| --- | --- | --- |
| Expanded world, basic generation | **PASS (one reported run)** | The playtester reported that the Expanded configuration built successfully, and supplied a screenshot of turn 0 (4000 BC) with a selected unit, terrain, rivers, a sixteen-player scoreboard and the whole-world minimap. The screenshot is not stored in this repository. World size, wrap, variation, sea level and seed were not recorded |
| Geography | **ONE FINDING** | The sea down the middle of the map was "extremely compacted". Measured in the offline harness for that commit, open water beside Griffonstone on a Huge map was three to seven plots across. The playtester asked for one or two more plots on each side |
| AI auto-play | **STARTED, NO RESULT RECORDED** | The playtester started AI auto-play on the map. No outcome has been reported |
| Everything else in the table above | **NOT RUN** | Third-option discovery in Custom Game is implied by the run but was not separately described |

The next revision
([`ad619b3`](https://github.com/SuperXANA/MLPCiv/commit/ad619b3d957f24d69f68f0f6a578af1a9286a389))
answered the finding with `_X_SEA_ROOM`, which parts the Celestial Sea's
shores by `.015` of the map's width on each side: nearly two plots a side on
Huge.

## November 28, 2026 gameplay evidence: the wider Celestial Sea

Reported by the playtester for `ad619b3`, with an in-game minimap picture. The
settings, seed, installed script hash and logs were not recorded.

| Runtime check | Status | Evidence and scope |
| --- | --- | --- |
| Expanded world, generation with sea room | **PASS (reported)** | "The new map is working well." The minimap shows the three mainlands with open water down the middle |
| Celestial Sea | **PASS (reported)** | "The expanded Celestial Sea is an effective waterway for naval battles" |
| AI auto-play | **PASS (reported)** | "The autoplay AI was able to play the map effectively, with numerous leaders winning different methods from different positions." Number of games, length and settings not recorded |
| Geography | **TWO FINDINGS** | The second and third continents (Ponyland with Horsetrailia, and Zebrica) "don't have much water separation between them"; and at mid-height the land runs to the left and right edges of the map, where one or two more water plots were wanted |
| Options | **REQUESTED** | Support for the game's Climate setting, in both worlds |
| Everything else in the first table | **NOT RUN** | |

This revision answers both findings with three more rows of `_X_SEA_ROOM` (the
Great Inland Sea and its channel to the Asparus Sea, and one row down each
edge of the map) and adds the Climate setting. **It has not been generated in
Civilization IV yet.** When it is:

* Compare the minimap with `docs/equus_expanded_preview.png`. Ponyland and
  Zebrica should be parted by a channel several plots wide from the Griffish
  Isles round to Bridle Bay, and Zebrica from Horsetrailia likewise. At
  mid-height, expect at least two plots of sea along both edges on a Huge map.
* Check that Trottingham Bridge, the Griffonstone trestle and Horsetrailia's
  isthmus still join their shores.
* Check that Climate can be selected, in both worlds, and compare each climate
  with `docs/equus_climates_preview.png`: Cold should bring snow and tundra
  well south of the Crystal Empire (whose valley stays green) and thicker
  pack ice, with the sea lanes still open; Arid should swell every desert;
  Tropical should spread the jungles and thin the snow; Rocky should thicken
  the ranges and leave the passes open. Coasts should not depend on the
  climate.
* The Known World under Temperate should be the map of November 8 with the
  Trottingham strait cut through it (see the next list). For a given seed its
  rivers, forests, resources and starting positions will not be those of an
  older game: the game places them after the script, on three continents now.

For the Known World's strait, also not yet generated in the game:

* Compare the minimap with `docs/equus_known_preview.png`. Expect a sea
  behind the Yaket Range in the middle of the top edge, and a narrow strait
  from it down to the bay at Trottingham, one plot wide at its narrowest.
* Equestria and Griffonstone should be separate continents: no land unit can
  walk between them, and a ship can sail from the Celestial Sea to the top
  edge. The Griffish Isles should be an island in the strait's mouth.
* Look at where the game starts civilizations: Griffonstone is now a
  continent of about an eighth of the land, reachable only by ship.
* With `KNOWN_BRIDGE_IS_LAND = True`, a one-plot causeway should cross the
  strait at the railway bridge, and the water north of it should be cut off.

## November 29, 2026 gameplay evidence: the HintedWorld engine

Reported by the playtester for branch `PyEquusHintedWorld`, whose only commit
at the time was
[`87b34ce`](https://github.com/SuperXANA/MLPCiv/commit/87b34ce498ffed114d2e44d3290028a4be5a6983),
with one screenshot of each world. Both were generated with the
**HintedWorld fractal** engine at **Huge** size and **Standard** Atlas
variation. Wrap, sea level, climate, seed, the installed script's hash and
the logs were not recorded.

| Expanded | Known World |
| --- | --- |
| ![Expanded world in the game, HintedWorld engine](equus_hinted_ingame_expanded.webp) | ![Known World in the game, HintedWorld engine](equus_hinted_ingame_known.webp) |

| Runtime check | Status | Evidence and scope |
| --- | --- | --- |
| Expanded world, fractal engine, basic generation | **PASS (one reported run)** | Screenshot of turn 0 (4000 BCE) with a selected unit, a bay and coast, grassland, forest, resources, an eighteen-row scoreboard and the whole-world minimap |
| Known World, fractal engine, basic generation | **PASS (one reported run)** | Screenshot of turn 0 (4000 BCE) with a selected unit, two shores across open water, resources, an eighteen-row scoreboard and the whole-map minimap |
| Resemblance to the atlas | **PASS (reported)** | "Both are working in game and match the painted atlas beat for beat." Whether a painted-atlas game of this revision was generated beside them was not recorded |
| `fracInitHints` with exponents 7 and 7 | **PASS (follows from the above)** | Both runs are Huge, where the engine passes 7, 7, a pair no stock script uses, with a coast lattice of 32 x 32 intervals and a relief lattice of 64 x 64. Two coherent maps mean that the game and the script agree about both lattices: a disagreement would have scrambled the land |
| Pinned lanes and causeways | **EXERCISED** | Standard variation on a Huge map halves the lattice, so `pinFixedPlots()` ran in both worlds. Its effect was not examined separately |
| Fourth option in the original branch's Custom Game | **IMPLIED** | The engine was chosen, or left at the default. The combined script's fifth row was not tested |
| Everything else | **NOT RUN** | See the list below |

What the two minimaps show, as read from the screenshots:

* **Expanded.** Equestria down the west side with its deserts in the south;
  the Celestial Sea down the middle; Ponyland and the Fields of Forever in
  the north-east; the Great Inland Sea curving round Saddle Arabia's desert;
  Zebrica below it; Horsetrailia in the east; water along both edges; patches
  of ice along the top edge and ice across the whole bottom edge. All of this
  is as in the Standard picture of `docs/equus_hinted_preview.png`.
* **Known World.** The snowy rim across the top with the sea behind the Yaket
  Range let into it; a strait from that sea down the east side to the
  Celestial Sea; Griffonstone and, below a gap of water, the Dragon lands
  along the east edge; San Palomino, the Badlands and the Bone Dry Desert;
  the Storm Realm in the south-west and Mount Aris in the south-east; pack
  ice along the bottom. By the minimap's frame, the main view is at the north
  end of the Celestial Sea, where the strait comes down.

This is also the first time this revision's later tables have been used in
the game at all: the Trottingham strait, its lanes, and the three newer rows of
`_X_SEA_ROOM` are read by both engines. The two lists that close the previous
section were written for the painted atlas, though, and no painted-atlas game
of this revision has been reported.

Not yet done for the fractal engine:

* **The other sizes.** Only 7, 7 has run. Standard and Large Expanded maps
  pass 7, 6; Tiny to Large Known World maps and Small Expanded 6, 6; Tiny
  Expanded 6, 5; Duel 5, 5.
* **Subtle and Lively.** Subtle is the one setting at which nothing is pinned
  on a Huge map, and Lively quarters the Known World's lattice.
* **The continents, tested rather than seen.** On the minimap the Known World
  has its three and the Expanded world its three mainlands. Walking a unit
  across each causeway and sailing a ship up the Trottingham strait to the
  top edge would settle it.
* **Sea level, wrap and climate**; **diagnostics on**, with the logs kept;
  **AI auto-play**; **save and reload**.

## The HintedWorld engine runtime checklist

**First run reported November 29, 2026**: both worlds, Huge, Standard
variation, on the HintedWorld-only branch. Start with Harmony on the
combined branch to test the engine separately from World Fade. Its fifth map
option, **Landmass engine**, chooses HintedWorld fractal or Painted atlas.
Select Painted atlas to compare the two at the same settings.

The test bench runs the engine under CPython 2.4.6 against AdvCiv 1.14's own
`CvMapGeneratorUtil.py`, with a port of the DLL's `CvFractal.cpp` in place of
the game's `CyFractal`. What that cannot show, in the order worth checking:

1. **The call into the game.** `EquusHintedWorld.generatePlotTypes()` makes two
   `CyFractal.fracInitHints()` calls, shaped argument for argument like the one
   in `CvMapGeneratorUtil.HintedWorld` (which Pangaea's Solid shoreline
   reaches), except for the last two arguments. Stock scripts only ever hint a
   fractal with the default exponents 7 and 6. This engine passes the pair that
   fits the map:

   | Exponents (x, y) | Duel | Tiny | Small | Standard | Large | Huge | XXL |
   | --- | --- | --- | --- | --- | --- | --- | --- |
   | Known World | 5, 5 | 6, 6 | 6, 6 | 6, 6 | 6, 6 | 7, 7 | 7, 7 |
   | Expanded | 5, 5 | 6, 5 | 6, 6 | 7, 6 | 7, 6 | 7, 7 | 7, 7 |

   The DLL's `CvFractal::fracInitInternal` handles any pair, and AdvCiv itself
   builds unhinted fractals with other pairs. The Python wrapper, though, is in
   the EXE and cannot be read. The first runs were Huge, so 7, 7 is now known
   to work in the game. Still to try: **Expanded world, Standard size** (the
   stock pair, 7 and 6), Duel (5, 5), Tiny Expanded (6, 5) and a Known World
   between Tiny and Large (6, 6).
2. **Look at the map, not only the logs.** If the game disagreed with the
   script about the size of the hint lattice, a release DLL would not stop: it
   only asserts in a debug build, and would read the hints at the wrong stride.
   That gives a valid map of scrambled land, not an error. A correct map is
   recognizably `docs/equus_hinted_preview.png`: the same continents as the
   painted atlas, with coasts that differ in detail.
3. **Logs.** With `EQUUS_DIAGNOSTICS = True`, expect
   `option[4] raw=0 effective=0 label=HintedWorld fractal` under
   `generatePlotTypes BEGIN`, together with the separate `option[3]` line
   for age, then the usual plot counts and `END`. A Python
   error inside the engine names `EquusHintedWorld`, `KnownHintedWorld` or
   `ExpandedHintedWorld` in the `PythonErr.log` traceback; a `BEGIN` without an
   `END` names the stage.
4. **Geography**, as in step 2 of the procedure below, for both worlds: three
   continents in the Known World with an open Trottingham strait; in the
   Expanded world three mainlands joined only by the two causeways, and ships
   able to reach every sea. Then the same settings with "Painted atlas".
5. **Atlas variation** on a Huge map: Subtle should hug the painted coast to
   within a plot or two; Standard and Lively use blocks twice and four times
   as large (Expanded: twice for both) and wander accordingly, with wider
   straits. On Duel to Small Expanded maps, and Duel Known World maps, the
   three settings differ only by the smooth warp.
6. **Sea level and wrap.** Low and High move the waterline by about eight and
   six points of the map, in both worlds. With Cylinder or Toroid the two
   edges are knitted together over the last lattice interval.
7. **Speed.** Under CPython 2.4.6 here, plot generation for a Huge Expanded
   map took 0.66 s with the fractal engine against 0.38 s with the painted
   atlas, with the fractals themselves computed in Python. In the game the
   fractals are the DLL's, and each height read crosses into it.
8. **Save and reload**, as for any new revision.

## December 3, 2026: the Age of the World option (not yet seen in the game)

The script gained a fourth map option, **Age of the World** (Harmony / Windigo
Winter / Daybreaker's Noon / Everfree Overgrowth / Random; default Harmony),
and a callback, `applyStartingPlotChanges`, that the DLL calls after starting
plots are chosen and normalized. No playtest evidence exists for it yet.

Use the [install manifest](Equus_World_Fade_Install.json) to pair the
four checked-in runtime files with the
[Release DLL](https://github.com/SuperXANA/AdvCiv/actions/runs/47260568595/artifacts/15806627885)
or the
[Debug DLL and symbols](https://github.com/SuperXANA/AdvCiv/actions/runs/47260568595/artifacts/15807682944).
Both archives are from the [MSVC 7.1 run](https://github.com/SuperXANA/AdvCiv/actions/runs/47260568595)
at `9df8ecae`. They contain clean MSBuild logs and verified binaries.
Use the DLL from the archive under `<mod>/Assets/CvGameCoreDLL.dll`. The
manifest lists the destination and SHA-256 of each file. Test in a copy of the
mod or keep exact backups so you can restore the prior installation.

Treat `CIV4PlotChangeAxisInfos.xml` and its schema as startup requirements
for the World Fade DLL. The DLL loads the table before `Equus.py` runs, so
Harmony cannot avoid a missing-table XML error. The text file supplies the
tooltips. The plain Equus path is the same map script with an older DLL and
Harmony, without the World Fade effect.

1. With the paired files installed, start BtS from a clean process and check
   XML and Python logs. For a focused smoke test, keep Expanded, Standard
   size, Flat wrap, Standard variation, Temperate and normal sea level fixed.
   Generate the four combinations of Harmony and Windigo Winter with
   HintedWorld fractal and Painted atlas. Verify the game reaches a playable
   turn each time and Harmony applies no temporary age with either engine.
   With diagnostics on, verify that changing the age changes `option[3]`
   only and changing the engine changes `option[4]` only. Repeat the same
   four combinations in the Known World.
2. In Windigo Winter, compare several land plots near and far from capitals
   and a water control. Near starts the effect should
   start one stage milder where a terrain transition exists. Plot help
   should show the next terrain, remaining turns, real terrain and fade
   pace. Water should be unchanged.
3. Play or autoplay several turns while the effect remains active. Record
   the turn and coordinates for at least one near-capital and one remote
   plot. For each, record the shown terrain and feature, the underlying
   terrain and feature if shown, the remaining timer and the fade pace.
   Save to a new filename. Return to the desktop, restart with the exact
   same DLL, script and XML, then load that save. Recheck the same turn and
   plots before advancing. Advance one turn and confirm the effect resumes
   rather than reapplying from its initial stage. Continue until a chosen
   plot passes through its next stage or restores its recorded base state.
4. Separately, regenerate a turn-zero map and verify the prior map's
   temporary terrain is gone. Try Daybreaker's Noon and Everfree Overgrowth
   once each and Random with different seeds. Check that AI civilizations
   found cities and that the rate indicator reflects relevant war or peace
   changes during Windigo Winter.

With `EQUUS_DIAGNOSTICS = True`, look for `applyStartingPlotChanges BEGIN`
and `END` during map creation. Preserve the save, before/after screenshots
or debugger observations, and the logs for the fresh and loaded sessions.
Build success alone does not establish any of these in-game outcomes.

## Runtime procedure for automated verification

This procedure must be run in Civilization IV. Standalone Python checks cannot
verify discovery in Custom Game, the embedded extension API, XML IDs, the
game's feature generator, starting positions, or saving/loading.

Before each run, record the integration commit, installed script hash, mod and
DLL build identity, world-size selection, wrap, variation, age, engine, sea
level, player count, and seed if the test setup exposes it. Record whether diagnostics are
enabled. Archive the logs before another launch can replace them. For scripted collection over SSH, copy the Windows
game profile's logs to a per-run directory on the controller after generation.
Keep successful and failed runs with their settings and screenshots.

1. **Discovery and a first generation.** Select Equus in Custom Game. Start a
   fresh Standard game with Flat wrap, Standard variation, and normal sea
   level, once for each world. Confirm that the game reaches a playable first
   turn. Check the logs
   for entry and successful completion of the plot, terrain, and feature
   callbacks, matching dimensions and array sizes, and no Equus traceback.
   An entry without a completion identifies the stage to investigate. A menu
   listing alone is not a successful-generation result.
2. **Geography, Known World.** Use WorldBuilder or a fully revealed diagnostic
   view and keep an overview screenshot. Check the northern snow belt and
   Crystal basin;
   central Equestria and the Ponyville valley between the Unicorn and Foal
   ranges; the Crystal Mountain passes; western desert/Badlands belts;
   Everfree and wetter southern/eastern woods; eastern Griffonstone and Dragon
   Coast; their separating strait; the sea behind the Yaket Range and the
   Trottingham strait that parts Equestria from Griffonstone; southern Storm
   Realm; and offshore Mount Aris and small islands. Check that the atlas is not vertically reversed,
   that the southern sea ice and cooler Basalt Beach region are plausible,
   and that major land/water divisions survive the chosen resolution. Tiny
   details can be abstracted on small maps. Inspect starting positions and
   connections for practical playability as well as visual resemblance.

   **Geography, Expanded.** Compare an overview with the world picture and
   with `docs/equus_expanded_preview.png` (a harness rendering; the game's own
   fractals will place forests and jungles differently). Three mainlands:
   Equestria in the west, from the snowy Yak Range and Mt. Everhoof through
   the Appaloosan Mountains, San Palomino, Amarezonia's jungle and the
   Badlands to Froud Valley and the Bone Dry Desert; Ponyland, the Jewel
   Desert, Mt. Vehoovius, the open Fields of Forever, icy Antleria and, past
   the Sanchez Mountains and an isthmus, Horsetrailia with its outback; and
   Griffonstone, Saddle Arabia's desert, Zebrica's jungle, Abyssinia and the
   volcanic Dragon Lands. Between them the Celestial Sea, the Great Inland Sea
   with its Oranma strait, Bridle Bay and the Asparus Sea. Offshore: Mount
   Aris, Black Skull Island, the Storm King's Realm, the Galloppingos, the
   Monkey Dancing Islands. Frozen at both ends: pack ice along the top edge;
   Agarica, the Mysterious South and the Great Iceberg Barrier along the
   bottom, with an ice-free lane north of the barrier. Check both bridges: by
   default Trottingham Bridge (Equestria to Ponyland, far north) and the
   Griffonstone trestle (Ponyland to Griffonstone) are one-plot causeways that
   land units can cross; with `EXPANDED_BRIDGES_ARE_LAND = False` each is a
   strait. With causeways the Frozen North becomes an inland sea. The
   Celestial Sea, the Great Inland Sea and the channel on to the Asparus Sea
   are deliberately wider than the picture draws them (`_X_SEA_ROOM`), and
   the land stands in from the western and eastern edges, so the mainlands
   sit a plot or two farther apart than in the picture. Expect a little over
   half of the map to be land, well above a Fractal map's share: the picture
   leaves little room for ocean, so a given size holds more territory than
   usual.
3. **Map sizes.** Generate a fresh game at each available size with default
   options, for each world. The script returns cells; the AdvCiv map path
   scales each axis by four when a script sets its own grid (`CvMap::reset`,
   advc.137). Compare the logged **actual** dimensions with these tables.
   Where the installed XML has different labels, match the world-size index.

   Equestria "Known World" (portrait, unchanged):

   | Index | Script label | Cells | Expected plots | Array entries |
   | --- | --- | --- | --- | ---: |
   | 0 | Duel | 7 × 8 | 28 × 32 | 896 |
   | 1 | Tiny | 10 × 10 | 40 × 40 | 1,600 |
   | 2 | Small | 12 × 13 | 48 × 52 | 2,496 |
   | 3 | Standard | 16 × 17 | 64 × 68 | 4,352 |
   | 4 | Large | 19 × 20 | 76 × 80 | 6,080 |
   | 5 | Huge | 24 × 26 | 96 × 104 | 9,984 |
   | 6 | XXL | 30 × 31 | 120 × 124 | 14,880 |

   Equestria "Expanded" (landscape; the picture is 1.5 : 1). The last column
   is what AdvCiv 1.14's `CIV4WorldInfo.xml` gives the same size on a script
   without a grid of its own, for comparison:

   | Index | Script label | Cells | Expected plots | Array entries | XML plots |
   | --- | --- | --- | --- | ---: | --- |
   | 0 | Duel | 9 × 6 | 36 × 24 | 864 | 36 × 26 |
   | 1 | Tiny | 12 × 8 | 48 × 32 | 1,536 | 46 × 34 |
   | 2 | Small | 16 × 11 | 64 × 44 | 2,816 | 60 × 44 |
   | 3 | Standard | 20 × 14 | 80 × 56 | 4,480 | 78 × 56 |
   | 4 | Large | 24 × 16 | 96 × 64 | 6,144 | 94 × 68 |
   | 5 | Huge | 30 × 21 | 120 × 84 | 10,080 | 120 × 84 |
   | 6 | XXL | 37 × 25 | 148 × 100 | 14,800 | 146 × 102 |

4. **Options, sea level and climate.** At least on Duel, Standard, and the largest
   available size, try Subtle/Standard/Lively variation and Low/Normal/High sea
   level in fresh games, and each Climate at least once in each world. Exercise Flat, Cylinder, and Toroid wrap; inspect the
   corresponding map edges and confirm the intended X/Y wrapping. Cover all
   nine wrap/variation pairs on Standard if time permits. Expect familiar
   regional structure with seeded coastline, relief, and biome variation.
   Confirm the selected values in the logs: with diagnostics on, each stage
   writes `sea_level=N climate=N`, the positions of the chosen entries in the
   game's XML (stock order: Temperate 0, Tropical 1, Arid 2, Rocky 3, Cold 4). Changing game settings can change
   the RNG sequence; screenshots across unrelated seeds are a plausibility
   check, not an exact reproducibility test.
5. **Diagnostics comparison.** If the runtime harness can reproduce the same
   initial map RNG state and settings, compare a run with diagnostics off to
   one with diagnostics on. Maps should match. Do not reset or draw from the
   RNG just to print a seed. If the harness cannot reproduce the initial state,
   record this runtime comparison as pending; the source-level equivalence
   checks remain useful but do not substitute for the real game.
6. **Fresh-game save and reload.** From a newly generated Equus game, play or
   autoplay several turns, save under a new test filename, exit to desktop,
   restart the same installed mod/DLL/script, and load that save. Confirm the
   world dimensions, map/terrain/features, current turn, cities, and units are
   preserved; advance another turn and save again. Loading must use the
   dimensions stored in the save (`getGridSize([-1])` returns `[]`), not generate
   a replacement world. Inspect the new session's error log. Repeat on a small
   and a large map. This verifies saves created by these tests; no prior
   feature-branch save history is assumed.

Use this evidence record for each run:

| Item | Record |
| --- | --- |
| Commit / installed script hash / DLL identity | |
| World (Known World / Expanded) and its bridge setting | |
| Age of the World (slot 3) / Landmass engine (slot 4) | |
| Size / actual width × height / options / sea level / climate / seed if available | |
| Equus listed and selected | PASS / FAIL / NOT RUN |
| Generation reached playable turn | PASS / FAIL / NOT RUN |
| Diagnostics setting / native log collection / callback completion | Setting and PASS / FAIL / NOT RUN |
| Size and option checks for this configuration | PASS / FAIL / NOT RUN |
| Same-seed diagnostics comparison | PASS / FAIL / NOT RUN |
| Geographic overview and starting-position review | PASS / FAIL / NOT RUN |
| Log archive and screenshot filenames | |
| Fresh-game save/reload and subsequent turn | PASS / FAIL / NOT RUN |
| Error details / last completed stage | |

## Offline validation

[Equus source validation](Equus_Source_Validation.md) records the standalone
Python results. The harnesses use deterministic Civ API test doubles to check
dimensions, array sizes, options, output equivalence, and RNG call order.
