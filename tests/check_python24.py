#!/usr/bin/env python
"""Compile/import/generation smoke test for an actual CPython 2.4 interpreter.

Run: /path/to/python2.4 tests/check_python24.py
Civ extension objects, fractals, legality rules and feature utility are stubs.
This checks interpreter compatibility and observational instrumentation, not
the DLL, actual feature utility implementation, map selection or save loading.

Both atlases are generated: the Known World under the Temperate climate is
compared with the pinned baseline, the Expanded world with itself (diagnostics
off and on), and then both worlds once under every other climate.
The HintedWorld engine then draws both worlds at every size, and once under
every other climate. For it the real CvMapGeneratorUtil.py of AdvCiv 1.14
(tests/fixtures) is executed as it stands, and CyFractal is the port of
CvFractal.cpp in tests/civ_fractal.py.
The two added option slots and the World Fade callback are checked with a
DLL stand-in for both engines.
With --digests the script instead prints one checksum per generated map, for
tests/check_equus.py to compare with its own Python 3 run of the same script.
"""
import os
import sys
import types
from StringIO import StringIO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tests'))
import civ_fractal

KNOWN, EXPANDED = 0, 1  # choices of the "Alternative Universe Expansions" option
HINTED, ATLAS = 0, 1    # choices of the "Landmass engine" option
WORLD_SIZES = (((7, 8), (10, 10), (12, 13), (16, 17), (19, 20), (24, 26), (30, 31)),
               ((9, 6), (12, 8), (16, 11), (20, 14), (24, 16), (30, 21), (37, 25)))
HARMONY = 0
AGE_AXES = ['PLOT_CHANGE_AXIS_WINDIGO_WINTER',
            'PLOT_CHANGE_AXIS_DAYBREAKERS_NOON',
            'PLOT_CHANGE_AXIS_EVERFREE_OVERGROWTH']
TERRAINS = ['GRASS', 'PLAINS', 'DESERT', 'TUNDRA', 'SNOW']
# As in tests/check_equus.py: the stock CIV4ClimateInfo.xml, and one test row.
CLIMATES = (
    ("CLIMATE_TEMPERATE", 0, 5, 5, 25, 0.0, 0.0, 0.0, 0.0, 0.0, 0.95, 0.25),
    ("CLIMATE_TROPICAL", -10, 2, 5, 25, 0.1, 0.1, 0.0, 0.0, 0.0, 0.95, 0.20),
    ("CLIMATE_ARID", 20, 6, 5, 25, 0.0, 0.0, 0.0, -0.1, 0.1, 0.95, 0.20),
    ("CLIMATE_ROCKY", 0, 5, 7, 35, -0.025, -0.05, 0.0, 0.0, -0.05, 0.95, 0.25),
    ("CLIMATE_COLD", -10, 6, 5, 25, -0.1, -0.15, 0.0, 0.0, -0.1, 0.9, 0.5),
    ("CLIMATE_TEST_GENTLE", -5, 4, 3, 15, 0.05, 0.05, 0.0, 0.0, 0.0, 0.97, 0.20),
)


class ClimateInfo:
    def __init__(self, row): self.row = row
    def getDesertPercentChange(self): return self.row[1]
    def getJungleLatitude(self): return self.row[2]
    def getHillRange(self): return self.row[3]
    def getPeakPercent(self): return self.row[4]
    def getSnowLatitudeChange(self): return self.row[5]
    def getTundraLatitudeChange(self): return self.row[6]
    def getGrassLatitudeChange(self): return self.row[7]
    def getDesertBottomLatitudeChange(self): return self.row[8]
    def getDesertTopLatitudeChange(self): return self.row[9]
    def getIceLatitude(self): return self.row[10]
    def getRandIceLatitude(self): return self.row[11]


class PlotTypes:
    PLOT_OCEAN, PLOT_LAND, PLOT_HILLS, PLOT_PEAK = range(4)


class Plot:
    def __init__(self):
        self.kind, self.terrain, self.feature = 0, 20, -1
    def isWater(self): return self.kind == 0
    def isPeak(self): return self.kind == 3
    def isLake(self): return False
    def getTerrainType(self): return self.terrain
    def getFeatureType(self): return self.feature
    def canHaveFeature(self, feature):
        # As in tests/check_equus.py: AdvCiv 1.14's terrains for each feature.
        if self.feature != -1 or self.isPeak(): return False
        if feature == 30: return self.isWater()
        if self.isWater(): return False
        if feature == 31: return self.terrain in (10, 11)
        return self.terrain in (10, 11, 13)
    def setFeatureType(self, feature, variety): self.feature = feature


class Fractal:
    def __init__(self, salt): self.salt = salt
    def getHeightFromPercent(self, percent): return int(255 * percent / 100)
    def getHeight(self, x, y): return (x * 131 + y * 73 + self.salt) % 256


class GameOptionTypes:
    GAMEOPTION_TRUE_STARTS = 0


def shuffle(count, rand):
    # CvUtil.shuffle, which is CvRandom::shuffle in the DLL.
    order = range(count)
    for index in xrange(count):
        other = rand.get(count - index, None) + index
        order[index], order[other] = order[other], order[index]
    return order


class Environment:
    def __init__(self, size, options=(0, 1, KNOWN), sea=1, climate=0):
        self.climate = climate
        atlas = KNOWN
        if len(options) > 2: atlas = options[2]
        self.width, self.height = [value * 4 for value in WORLD_SIZES[atlas][size]]
        self.options, self.sea = options, sea
        self.plots = [Plot() for unused in xrange(self.width * self.height)]
        self.state, self.calls, self.fades = 1234, [], []
    def getGridWidth(self): return self.width
    def getGridHeight(self): return self.height
    def getNumCustomMapOptions(self): return len(self.options)
    def getCustomMapOption(self, index):
        assert 0 <= index < len(self.options), "CvInitCore debug option bounds"
        return self.options[index]
    def getSeaLevel(self): return self.sea
    def plot(self, x, y): return self.plots[y * self.width + x]
    def getGame(self): return self
    def getMap(self): return self
    def isOption(self, option): return False  # no True Starts
    def isWrapX(self): return self.getCustomMapOption(0) in (1, 2)
    def isWrapY(self): return self.getCustomMapOption(0) == 2
    def getMapFractalFlags(self):  # CvMap::getMapFractalFlags
        flags = 0
        if self.isWrapX(): flags |= civ_fractal.FracVals.FRAC_WRAP_X
        if self.isWrapY(): flags |= civ_fractal.FracVals.FRAC_WRAP_Y
        return flags
    def getMapRand(self): return self
    def getSeaLevelInfo(self, sea): return self
    def getSeaLevelChange(self): return (-8, 0, 6)[self.sea]  # AdvCiv 1.14 XML
    def getClimate(self): return self.climate
    def getClimateInfo(self, index):
        if 0 <= index < len(CLIMATES): return ClimateInfo(CLIMATES[index])
        return None
    def getInfoTypeForString(self, key):
        if key.startswith('CLIMATE_'):
            names = [row[0] for row in CLIMATES]
            if key in names: return names.index(key)
            return -1
        if key.startswith('PLOT_CHANGE_AXIS_'):
            if key in AGE_AXES: return AGE_AXES.index(key)
            return -1
        return 10 + TERRAINS.index(key[len('TERRAIN_'):])
    def applyWorldPlotChangeAxis(self, axis, percent):
        self.fades.append((axis, percent))
        return 1000 + axis
    def getText(self, label, args): return unicode(label)
    def get(self, upper, label):
        self.state = (1103515245 * self.state + 12345) & 0x7fffffff
        result = self.state % upper
        self.calls.append((upper, label, result))
        return result
    def load(self, path, diagnostics):
        environment = self
        extension = types.ModuleType('CvPythonExtensions')
        extension.CyGlobalContext = lambda: environment
        extension.CyTranslator = lambda: environment
        extension.CyMap = lambda: environment
        extension.CyGame = lambda: environment
        extension.PlotTypes = PlotTypes
        extension.CyFractal = civ_fractal.CyFractal
        extension.GameOptionTypes = GameOptionTypes
        helpers = types.ModuleType('CvUtil')
        helpers.shuffle = shuffle
        sys.modules['CvPythonExtensions'] = extension
        sys.modules['CvUtil'] = helpers
        # AdvCiv 1.14's own utility module, executed as the game executes it.
        utility = types.ModuleType('CvMapGeneratorUtil')
        execfile(os.path.join(ROOT, 'tests', 'fixtures', 'CvMapGeneratorUtil_advc114.py'),
                 utility.__dict__)
        class FeatureGenerator:
            def __init__(self):
                self.iGridW, self.iGridH = environment.width, environment.height
                self.mapRand = environment
                self.featureIce, self.featureJungle, self.featureForest = 30, 31, 32
                self.forests = Fractal(environment.get(256, 'stub forest'))
                self.jungles = Fractal(environment.get(256, 'stub jungle'))
            def addFeatures(self):
                for y in xrange(self.iGridH):
                    for x in xrange(self.iGridW):
                        plot = environment.plot(x, y)
                        latitude = self.getLatitudeAtPlot(x, y)
                        self.addIceAtPlot(plot, x, y, latitude)
                        self.addJunglesAtPlot(plot, x, y, latitude)
                        self.addForestsAtPlot(plot, x, y, latitude)
        # Its FeatureGenerator needs the game's feature XML; the stand-in
        # above takes its place, as it always has in this check.
        utility.FeatureGenerator = FeatureGenerator
        sys.modules['CvMapGeneratorUtil'] = utility
        module = types.ModuleType('equus_python24_check')
        # execfile performs real Python 2.4 parsing, compilation and execution.
        execfile(path, module.__dict__)
        module.EQUUS_DIAGNOSTICS = diagnostics
        return module


def run(path, size, diagnostics, atlas=None, climate=0, strait=True, bridge=False,
        engine=None, age=None):
    # atlas None: a game stored before the third option existed (two options).
    # strait False: empty the Known World's Trottingham strait table, which
    # gives the land bridge of the pinned baseline.
    # bridge True: lay the Known World's causeway across the strait.
    # engine None: a game stored without a fifth slot, which the painted
    # atlas draws. HINTED: the fractal engine.
    options = (size % 3, size % 3)
    if atlas is not None: options = options + (atlas,)
    if age is not None or engine is not None:
        assert atlas is not None
        if age is None: age = HARMONY
        options = options + (age,)
    if engine is not None: options = options + (engine,)
    environment = Environment(size, options, size % 3, climate)
    module = environment.load(path, diagnostics)
    if not strait: module._TROTTINGHAM_STRAIT = ()
    if bridge: module.KNOWN_BRIDGE_IS_LAND = True
    sizes = WORLD_SIZES[atlas or KNOWN]
    output, errors = StringIO(), StringIO()
    oldout, olderr = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = output, errors
    try:
        assert module.getGridSize([size]) == sizes[size]
        assert module.getGridSize([-1]) == []
        plots = module.generatePlotTypes()
        assert len(plots) == environment.width * environment.height
        for index, value in enumerate(plots): environment.plots[index].kind = value
        terrains = module.generateTerrainTypes()
        assert len(terrains) == len(plots)
        for index, value in enumerate(terrains): environment.plots[index].terrain = value
        assert module.addFeatures() == 0
    finally:
        sys.stdout, sys.stderr = oldout, olderr
    return (plots, terrains, [plot.feature for plot in environment.plots],
            environment.calls), output.getvalue() + errors.getvalue()


def digest(values):
    # FNV-1a over small integers; tests/check_equus.py computes the same.
    state = 2166136261
    for value in values:
        state = ((state ^ (value & 0xff)) * 16777619) & 0xffffffff
        state = ((state ^ ((value >> 8) & 0xff)) * 16777619) & 0xffffffff
    return state


def map_digest(result):
    plots, terrains, features, calls = result
    return '%08x' % digest(list(plots) + list(terrains) +
                           [feature + 1 for feature in features] +
                           [call[2] for call in calls])


def check_logs(logs):
    for stage in ('getGridSize', 'generatePlotTypes', 'generateTerrainTypes', 'addFeatures'):
        assert stage + ' BEGIN' in logs and stage + ' END' in logs
    assert 'WARN' not in logs and 'ERROR' not in logs, logs


def check_world_options(installed):
    for atlas in (KNOWN, EXPANDED):
        for engine in (HINTED, ATLAS):
            base, unused = run(installed, 0, False, atlas, engine=engine)
            for age in xrange(5):
                environment = Environment(0, (0, 1, atlas, age, engine))
                module = environment.load(installed, False)
                assert module.getNumCustomMapOptions() == 5
                assert module.WORLD_AGE == 3 and module.LANDMASS_ENGINE == 4
                assert module.getCustomMapOptionDefault([4]) == HINTED
                assert module._engine() == engine
                result = module.applyStartingPlotChanges()
                rolled = age
                if age == 4:
                    assert len(environment.calls) == 1
                    assert environment.calls[0][:2] == (4, 'Equus age of the world')
                    rolled = environment.calls[0][2]
                else:
                    assert not environment.calls
                if rolled == HARMONY:
                    assert not environment.fades and result == 0
                else:
                    assert environment.fades == [(rolled - 1, 100)]
                    assert result == 1000 + rolled - 1
                draw, unused = run(installed, 0, False, atlas, engine=engine, age=age)
                assert draw == base, 'World age changed generation before the callback'
    for legacy in ((), (0, 1), (0, 1, KNOWN), (0, 1, EXPANDED, 1)):
        environment = Environment(0, legacy)
        module = environment.load(installed, False)
        assert module._engine() == ATLAS
        result = module.applyStartingPlotChanges()
        if len(legacy) == 4:
            assert environment.fades == [(0, 100)] and result == 1000
        else:
            assert not environment.fades and result == 0
        assert not environment.calls


def main():
    assert sys.version_info[:2] == (2, 4), 'Use CPython 2.4 for this check'
    baseline = os.path.join(ROOT, 'tests', 'fixtures', 'Equus_02add351.py')
    installed = os.path.join(ROOT, 'PrivateMaps', 'Equus.py')
    digests = '--digests' in sys.argv[1:]
    if not digests:
        check_world_options(installed)
    for size in xrange(len(WORLD_SIZES[KNOWN])):
        expected, unused = run(baseline, size, False)
        legacy, unused = run(installed, size, False, strait=False)
        bridged, unused = run(installed, size, False, KNOWN, strait=False)
        logged, unused = run(installed, size, True, KNOWN, strait=False)
        assert expected == legacy == bridged == logged, 'Output or RNG trace changed'
        # The default map: the same random draws, and plots that differ from the
        # baseline only by becoming ocean (the Trottingham strait).
        disabled, quiet = run(installed, size, False, KNOWN)
        enabled, logs = run(installed, size, True, KNOWN)
        assert disabled == enabled, 'Diagnostics changed the Known World'
        assert quiet == '', 'Disabled logger wrote output'
        check_logs(logs)
        assert disabled[3] == expected[3], 'The strait changed the RNG trace'
        opened = 0
        for index in xrange(len(expected[0])):
            if disabled[0][index] != expected[0][index]:
                opened += 1
                assert disabled[0][index] == PlotTypes.PLOT_OCEAN and disabled[2][index] == -1
            elif disabled[0][index] != PlotTypes.PLOT_OCEAN:
                # land that the strait left alone keeps its terrain and feature
                assert disabled[1][index] == expected[1][index], 'Terrain changed'
                assert disabled[2][index] == expected[2][index], 'Feature changed'
        assert opened > 3, 'No strait'
        # The causeway: the same draws again, and flat land across the strait.
        crossed, quiet = run(installed, size, False, KNOWN, bridge=True)
        logged, logs = run(installed, size, True, KNOWN, bridge=True)
        assert crossed == logged, 'Diagnostics changed the causeway'
        check_logs(logs)
        assert crossed[3] == expected[3], 'The causeway changed the RNG trace'
        laid = [index for index in xrange(len(expected[0]))
                if crossed[0][index] != disabled[0][index]]
        assert laid, 'No causeway'
        for index in laid:
            assert crossed[0][index] == PlotTypes.PLOT_LAND
        if digests:
            print('digest %d %d %d %d %d 0 0 %s' % (KNOWN, size, size % 3, size % 3, size % 3,
                                                   map_digest(disabled)))
            print('digest %d %d %d %d %d 0 1 %s' % (KNOWN, size, size % 3, size % 3, size % 3,
                                                   map_digest(crossed)))
    for size in xrange(len(WORLD_SIZES[EXPANDED])):
        disabled, quiet = run(installed, size, False, EXPANDED)
        enabled, logs = run(installed, size, True, EXPANDED)
        assert disabled == enabled, 'Diagnostics changed the Expanded world'
        assert quiet == '', 'Disabled logger wrote output'
        check_logs(logs)
        plots, terrains, features, calls = disabled
        land = len([plot for plot in plots if plot]) / float(len(plots))
        assert 0.45 < land < 0.72, land
        assert PlotTypes.PLOT_PEAK in plots and PlotTypes.PLOT_HILLS in plots
        assert 30 in features and 31 in features and 32 in features
        for upper, label, result in calls:
            assert 'expanded' in label or label.startswith('stub '), label
        if digests:
            print('digest %d %d %d %d %d 0 0 %s' % (EXPANDED, size, size % 3, size % 3, size % 3,
                                                   map_digest(disabled)))
    # Every other climate, once in each world, on a different size each time.
    for climate in xrange(1, len(CLIMATES)):
        for atlas in (KNOWN, EXPANDED):
            size = (climate + atlas) % len(WORLD_SIZES[atlas])
            temperate, unused = run(installed, size, False, atlas)
            disabled, quiet = run(installed, size, False, atlas, climate)
            enabled, logs = run(installed, size, True, atlas, climate)
            assert disabled == enabled, 'Diagnostics changed a climate'
            assert quiet == '', 'Disabled logger wrote output'
            check_logs(logs)
            assert disabled[1] != temperate[1], 'A climate left the terrain as it was'
            if digests:
                print('digest %d %d %d %d %d %d 0 %s' % (atlas, size, size % 3, size % 3,
                                                         size % 3, climate, map_digest(disabled)))
    # The causeway under the Rocky climate, whose relief pass must leave it flat.
    rocky, unused = run(installed, 2, False, KNOWN, 3, bridge=True)
    plain, unused = run(installed, 2, False, KNOWN, 3)
    assert rocky[0] != plain[0], 'No causeway under Rocky'
    if digests:
        print('digest %d 2 2 2 2 3 1 %s' % (KNOWN, map_digest(rocky)))
    # The HintedWorld engine: both worlds at every size (which also takes it
    # through every wrap, variation and sea level), then every other climate.
    hinted = 0
    for atlas in (KNOWN, EXPANDED):
        cases = [(size, 0) for size in xrange(len(WORLD_SIZES[atlas]))]
        cases += [((climate + atlas) % len(WORLD_SIZES[atlas]), climate)
                  for climate in xrange(1, len(CLIMATES))]
        for size, climate in cases:
            painted, unused = run(installed, size, False, atlas, climate, engine=ATLAS)
            stored, unused = run(installed, size, False, atlas, climate)
            assert painted == stored, 'Naming the painted atlas changed its map'
            disabled, quiet = run(installed, size, False, atlas, climate, engine=HINTED)
            enabled, logs = run(installed, size, True, atlas, climate, engine=HINTED)
            assert disabled == enabled, 'Diagnostics changed a hinted world'
            assert quiet == '', 'Disabled logger wrote output'
            check_logs(logs)
            plots, terrains, features, calls = disabled
            assert plots != painted[0], 'The fractal engine drew the painted atlas'
            # Only a sanity band here: the fractal engine answers Sea Level
            # as a stock map does, by points of the whole map, and on a
            # wrapping map it knits the picture's opposite edges together.
            # tests/check_equus.py compares the shares closely.
            land = len([plot for plot in plots if plot]) / float(len(plots))
            assert 0.40 < land < 0.75, (atlas, size, climate, land)
            assert PlotTypes.PLOT_PEAK in plots and PlotTypes.PLOT_HILLS in plots
            assert 'Fractal Gen 2' in [label for upper, label, result in calls]
            hinted += 4
            if digests:
                print('hinted %d %d %d %d %d %d %s' % (atlas, size, size % 3, size % 3, size % 3,
                                                       climate, map_digest(disabled)))
    if not digests:
        print('CPython %s: Known World 7 sizes x baseline, three with the strait table emptied, '
              'strait off/on, causeway off/on; Expanded 7 sizes x off/on; 5 other climates x '
              '2 worlds x temperate/off/on; the causeway under Rocky: 102 generation passes '
              'OK (Civ stubs). HintedWorld engine: %d more passes OK, on AdvCiv 1.14\'s own '
              'CvMapGeneratorUtil.py and a port of its CvFractal. Both engines x all world ages '
              'and legacy slot bounds OK.' %
              (sys.version.split()[0], hinted))


if __name__ == '__main__':
    main()
