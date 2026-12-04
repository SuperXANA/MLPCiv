"""CvFractal of AdvCiv 1.14, ported to Python for the Equus test harnesses.

Source: CvGameCoreDLL/CvFractal.cpp at SuperXANA/AdvCiv 1.14 (5970334). The
game's CyFractal is a thin wrapper that the EXE puts around that class, so
this is what a map script's fracInit / fracInitHints / getHeight /
getHeightFromPercent calls reach. The port keeps the C++ statement order,
its integer arithmetic and the order in which random numbers are drawn; all
values are non-negative wherever C++ and Python would round differently.

It runs unchanged under CPython 2.4 (tests/check_python24.py) and Python 3
(tests/check_equus.py), so the two harnesses cannot disagree about a height.

Not ported, and refused loudly rather than approximated: rifts
(fracInitRifts, FRAC_CENTER_RIFT), which no Equus code uses.

`random` is anything with get(upper, label), like the game's CyRandom. These
harnesses pass their own small generator, so a seed here does NOT reproduce
the map that the same seed gives in the game; the algorithm is the DLL's,
the dice are not.
"""

FLOAT_PRECISION = 1024  # advc.opt: was 1000


class FracVals:
    # CvFractal::Flags, and the two defaults that the EXE exposes with them.
    FRAC_WRAP_X = 1
    FRAC_WRAP_Y = 2
    FRAC_PERCENT = 4
    FRAC_POLAR = 8
    FRAC_CENTER_RIFT = 16
    FRAC_INVERT_HEIGHTS = 32
    DEFAULT_FRAC_X_EXP = 7
    DEFAULT_FRAC_Y_EXP = 6


def _clamp(value, low, high):
    if value < low:
        return low
    if value > high:
        return high
    return value


class CyFractal:
    FracVals = FracVals

    def __init__(self):
        self.frac = None
        self.hints_size = None  # (width, height) of the last hinted lattice

    def fracInit(self, iNewXs, iNewYs, iGrain, random, iFlags,
                 iFracXExp=FracVals.DEFAULT_FRAC_X_EXP,
                 iFracYExp=FracVals.DEFAULT_FRAC_Y_EXP):
        self._init(iNewXs, iNewYs, iGrain, random, None, iFlags, iFracXExp, iFracYExp)

    def fracInitHints(self, iNewXs, iNewYs, iGrain, random, iFlags, hints,
                      iFracXExp=FracVals.DEFAULT_FRAC_X_EXP,
                      iFracYExp=FracVals.DEFAULT_FRAC_Y_EXP):
        # The EXE copies the Python list into a byte array for the DLL. Be
        # stricter than the game would be: a float or an out-of-range value
        # here is a script bug, whatever the EXE would make of it.
        if not isinstance(hints, list):
            raise TypeError("fracInitHints needs a list of hints")
        for value in hints:
            if type(value) is not int or not 0 <= value <= 255:
                raise ValueError("a hint must be an int from 0 to 255, not %r" % (value,))
        # CvFractal::fracInitHinted: hinted fractals are never polar.
        self._init(iNewXs, iNewYs, iGrain, random, list(hints),
                   iFlags & ~FracVals.FRAC_POLAR, iFracXExp, iFracYExp)

    def fracInitRifts(self, *args):
        raise NotImplementedError("rifts are not ported")

    def _init(self, iNewXs, iNewYs, iGrain, random, hints, flags, iFracXExp, iFracYExp):
        # CvFractal::fracInitInternal
        bDefaultInternalDims = True  # advc.137
        if iFracXExp < 0 or iFracXExp == FracVals.DEFAULT_FRAC_X_EXP:
            iFracXExp = FracVals.DEFAULT_FRAC_X_EXP
        else:
            bDefaultInternalDims = False
        if iFracYExp < 0 or iFracYExp == FracVals.DEFAULT_FRAC_Y_EXP:
            iFracYExp = FracVals.DEFAULT_FRAC_Y_EXP
        else:
            bDefaultInternalDims = False
        # advc.137: taller internal dimensions for tall maps, unless hinted
        if bDefaultInternalDims and 2 * iNewXs < 3 * iNewYs and hints is None:
            iFracYExp += 1
            if 2 * iNewXs < iNewYs:
                iFracXExp -= 1
            if iNewXs >= 90 and iNewYs >= 70:
                iFracXExp += 1
                iFracYExp += 1
        if flags & FracVals.FRAC_CENTER_RIFT:
            raise NotImplementedError("FRAC_CENTER_RIFT is not ported")
        self.iFracXExp, self.iFracYExp = iFracXExp, iFracYExp
        iFracX = self.iFracX = 1 << iFracXExp
        iFracY = self.iFracY = 1 << iFracYExp
        frac = self.frac = [[0] * (iFracY + 1) for unused in range(iFracX + 1)]
        self.iXs, self.iYs, self.flags = iNewXs, iNewYs, flags
        self.iXInc = (iFracX * FLOAT_PRECISION) // iNewXs
        self.iYInc = (iFracY * FLOAT_PRECISION) // iNewYs

        iMinExp = min(iFracXExp, iFracYExp)
        iSmooth = _clamp(iMinExp - iGrain, 0, iMinExp)
        self.iSmooth = iSmooth
        bWrapX = (flags & FracVals.FRAC_WRAP_X) != 0
        bWrapY = (flags & FracVals.FRAC_WRAP_Y) != 0
        bPolar = (flags & FracVals.FRAC_POLAR) != 0
        iEdgeX, iEdgeY = 1, 1  # the extra row or column where the map does not wrap
        if bWrapX:
            iEdgeX = 0
        if bWrapY:
            iEdgeY = 0
        iHintsWidth = (1 << (iFracXExp - iSmooth)) + iEdgeX
        iHintsHeight = (1 << (iFracYExp - iSmooth)) + iEdgeY
        self.hints_size = None
        if hints is not None:
            # The DLL only asserts this in a debug build; a release build
            # would read the list at the wrong stride. Fail instead.
            if len(hints) != iHintsWidth * iHintsHeight:
                raise ValueError("pbyHints is the wrong size! %d hints for a %d x %d lattice" %
                                 (len(hints), iHintsWidth, iHintsHeight))
            self.hints_size = (iHintsWidth, iHintsHeight)
        iPolarHeight = 0  # polarHeight(): nonzero only for the "Fractal" map script

        for iPass in range(iSmooth, -1, -1):
            iScreen = (1 << (iPass + 1)) - 1  # screens out spots marked in earlier passes
            if bWrapY:
                for iX in range(iFracX + 1):
                    frac[iX][iFracY] = frac[iX][0]
            elif bPolar:
                for iX in range(iFracX + 1):
                    frac[iX][0] = iPolarHeight
                    frac[iX][iFracY] = iPolarHeight
            if bWrapX:
                for iY in range(iFracY + 1):
                    frac[iFracX][iY] = frac[0][iY]
            elif bPolar:
                for iY in range(iFracY + 1):
                    frac[0][iY] = iPolarHeight
                    frac[iFracX][iY] = iPolarHeight

            iSpread = 1 << (8 - iSmooth + iPass)
            iHalf = 1 << (7 - iSmooth + iPass)
            for iX in range((iFracX >> iPass) + iEdgeX):
                x = iX << iPass
                for iY in range((iFracY >> iPass) + iEdgeY):
                    y = iY << iPass
                    if iPass == iSmooth:  # the first pass sets the initial spots
                        if hints is None:
                            frac[x][y] = random.get(256, "Fractal Gen")
                        else:
                            frac[x][y] = hints[(iY % iHintsHeight) * iHintsWidth +
                                               (iX % iHintsWidth)]
                        continue
                    if x & iScreen:
                        if y & iScreen:  # (center)
                            iSum = (frac[(iX - 1) << iPass][(iY - 1) << iPass] +
                                    frac[(iX + 1) << iPass][(iY - 1) << iPass] +
                                    frac[(iX - 1) << iPass][(iY + 1) << iPass] +
                                    frac[(iX + 1) << iPass][(iY + 1) << iPass]) >> 2
                            iSum += random.get(iSpread, "Fractal Gen 2")
                        else:  # (horizontal)
                            iSum = (frac[(iX - 1) << iPass][y] +
                                    frac[(iX + 1) << iPass][y]) >> 1
                            iSum += random.get(iSpread, "Fractal Gen 3")
                    elif y & iScreen:  # (vertical)
                        iSum = (frac[x][(iY - 1) << iPass] +
                                frac[x][(iY + 1) << iPass]) >> 1
                        iSum += random.get(iSpread, "Fractal Gen 4")
                    else:
                        continue  # (corner) set in an earlier pass
                    frac[x][y] = _clamp(iSum - iHalf, 0, 255)

        if flags & FracVals.FRAC_INVERT_HEIGHTS:
            for iX in range(iFracX):
                for iY in range(iFracY):
                    frac[iX][iY] = 255 - frac[iX][iY]

    def getHeight(self, iX, iY):
        if not (0 <= iX < self.iXs and 0 <= iY < self.iYs):
            raise IndexError("getHeight(%d, %d) is off the %d x %d map" %
                             (iX, iY, self.iXs, self.iYs))
        frac = self.frac
        iLowX = (self.iXInc * iX) // FLOAT_PRECISION
        if iLowX > self.iFracX - 1:
            iLowX = self.iFracX - 1
        iLowY = (self.iYInc * iY) // FLOAT_PRECISION
        if iLowY > self.iFracY - 1:
            iLowY = self.iFracY - 1
        iErrX = self.iXInc * iX - iLowX * FLOAT_PRECISION
        iErrY = self.iYInc * iY - iLowY * FLOAT_PRECISION
        iSum = ((FLOAT_PRECISION - iErrX) * (FLOAT_PRECISION - iErrY) * frac[iLowX][iLowY] +
                iErrX * (FLOAT_PRECISION - iErrY) * frac[iLowX + 1][iLowY] +
                (FLOAT_PRECISION - iErrX) * iErrY * frac[iLowX][iLowY + 1] +
                iErrX * iErrY * frac[iLowX + 1][iLowY + 1])
        iHeight = _clamp(iSum // (FLOAT_PRECISION * FLOAT_PRECISION), 0, 255)
        if self.flags & FracVals.FRAC_PERCENT:
            return (iHeight * 100) >> 8
        return iHeight

    def getHeightFromPercent(self, iPercent):
        iPercent = _clamp(iPercent, 0, 100)
        # The C++ counts the cells below each estimate afresh; a histogram
        # gives the same counts.
        below = [0] * 257
        for iX in range(self.iFracX):
            column = self.frac[iX]
            for iY in range(self.iFracY):
                below[column[iY] + 1] += 1
        for value in range(1, 257):
            below[value] += below[value - 1]  # below[v] = cells with height < v
        iEstimate = 255 * iPercent // 100
        iLowerBound, iUpperBound = 0, 255
        while iEstimate != iLowerBound:
            if 100 * below[iEstimate] // self.iFracX // self.iFracY > iPercent:
                iUpperBound = iEstimate
            else:
                iLowerBound = iEstimate
            iEstimate = (iUpperBound + iLowerBound) // 2
        return iEstimate
