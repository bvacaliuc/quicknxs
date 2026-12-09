"""The bands of a LIQREF run (K9): what a sequence's settings say at a position, the arithmetic between the window's
fields and whole pixels, and a change of them (B3 to B5). No Qt, no library, no pyplot at import.

The library resolves the reflection along the detector's ``y`` (``RESOLVED`` pixels) and takes a low-resolution range
along its ``x`` (``ACROSS`` pixels): its own two numbers. A band is two whole pixels, both in; the library finds a bound
by equality, so a number between two pixels is not a band. ``read(settings, position)`` gives a ``Bands`` of four
members, each a value or ``None`` ("not taken"): ``peak`` ``(lo, hi)`` from ``RB_Ymin`` and ``RB_Ymax``,
``background`` the four numbers of ``BkgROI``'s entry (none of them 0, or two: the library then puts the peak's ends in
their place), ``subtract`` from ``useBS`` (absent, None or empty: True), ``low_resolution`` ``(x0, x1)`` from
``data_x_range``, one for the sequence. ``bounds`` gives the four numbers the library's sorter gives. ``ends``,
``fields`` and ``bound`` go between a field's one decimal and whole pixels: the whole pixel nearest, a tie upward, held
to the axis, a background's bound never 0. ``changed`` checks and writes a change of a position's bands into a copy of
the settings, as a whole or not at all (the model's ``set_bands``). ``said`` is the sentence the window says of them.
"""
import collections
import copy
import math

RESOLVED = 304  #: the pixels of the axis the library resolves along (the file's y): its literal n_y
ACROSS = 256  #: the pixels of the other axis (the file's x): its literal n_x

Bands = collections.namedtuple("Bands", ["peak", "background", "subtract", "low_resolution"])


def _error(text):
    from quicknxs.liqref.adapter import LiqrefError

    return LiqrefError(text)


def whole(value):
    """A whole pixel: an int that is not a bool, or a float whose ``is_integer()`` is true."""
    return (isinstance(value, int) and not isinstance(value, bool)) or (isinstance(value, float) and value.is_integer())


def _entry(settings, name, position):
    """The entry of the list ``name`` at ``position``, or a marker that there is none."""
    values = settings.get(name)
    if isinstance(values, (list, tuple)) and len(values) >= position:
        return values[position - 1]
    return _NONE


_NONE = object()


def _peak(lo, hi):
    return whole(lo) and whole(hi) and 0 <= lo < hi <= RESOLVED - 1


def _background(entry):
    return isinstance(entry, (list, tuple)) and len(entry) == 4 and \
        all(whole(value) and 0 <= value <= RESOLVED - 1 for value in entry) and \
        sum(value == 0 for value in entry) in (0, 2)


def _low_resolution(span):
    return isinstance(span, (list, tuple)) and len(span) == 2 and all(whole(value) for value in span) and \
        0 <= span[0] < span[1] <= ACROSS - 1


def _position(position):
    if isinstance(position, bool) or not isinstance(position, int) or position < 1:
        raise _error("a position is a whole number of 1 or more, not %r" % (position,))


def read(settings, position):
    """B3: the bands of ``position`` (1 or more) in the sequence's ``settings``."""
    _position(position)
    lo, hi = _entry(settings, "RB_Ymin", position), _entry(settings, "RB_Ymax", position)
    peak = (int(lo), int(hi)) if lo is not _NONE and hi is not _NONE and _peak(lo, hi) else None
    entry = _entry(settings, "BkgROI", position) if isinstance(settings.get("BkgROI"), list) else _NONE
    background = tuple(int(value) for value in entry) if entry is not _NONE and _background(entry) else None
    use = settings.get("useBS")
    if use is None or (isinstance(use, list) and not use):
        subtract = True
    else:
        flag = _entry(settings, "useBS", position) if isinstance(use, list) else _NONE
        subtract = bool(flag) if flag is not _NONE and isinstance(flag, (bool, int)) else None
    span = settings.get("data_x_range")
    low_resolution = (int(span[0]), int(span[1])) if _low_resolution(span) else None
    return Bands(peak, background, subtract, low_resolution)


def bounds(background, peak):
    """The four numbers the library's sorter gives: sorted where none is 0; where two are, the two that are not and the
    peak's ends, sorted; None where there is no background, or two zeros and no peak."""
    if background is None:
        return None
    if 0 not in background:
        return tuple(sorted(background))
    if peak is None:
        return None
    return tuple(sorted([value for value in background if value != 0] + list(peak)))


def ends(center, width, last):
    """B4: the band ``(lo, hi)`` a pair of fields of one decimal holds on an axis whose last pixel is ``last``."""
    p, w = int(round(center * 10)), int(round(width * 10))
    lo, hi = (2 * p - w + 10) // 20, (2 * p + w + 10) // 20
    lo = min(max(lo, 0), last - 1)
    hi = min(max(hi, lo + 1), last)
    return lo, hi


def fields(lo, hi):
    """The centre and the width a band shows in its two fields."""
    return (lo + hi) / 2.0, float(hi - lo)


def bound(x, last):
    """A background's bound from a place on the axis: the whole pixel nearest, a tie upward, never 0, at most
    ``last``."""
    return min(max(math.floor(x + 0.5), 1), last)


def changed(settings, position, runs, peak=None, background=None, subtract=None, low_resolution=None):
    """B5, steps 2 to 4: a copy of ``settings`` with the bands of ``position`` changed, and whether anything was
    written; each argument checked before anything is written (K2's error, naming it); an argument equal to what
    ``read`` gives now writes nothing."""
    now = read(settings, position)
    lists = {name: isinstance(settings.get(name), list) and len(settings[name]) >= position
             for name in ("RB_Ymin", "RB_Ymax", "BkgROI", "useBS")}
    if peak is not None:
        if not (isinstance(peak, (list, tuple)) and len(peak) == 2 and _peak(*peak)):
            raise _error("the peak %r is not two whole pixels within 0 to %d, the first below the second" %
                         (peak, RESOLVED - 1))
        if not (lists["RB_Ymin"] and lists["RB_Ymax"]):
            raise _error("the peak cannot be written: RB_Ymin and RB_Ymax do not hold position %d" % position)
    if background is not None:
        if not _background(background):
            raise _error("the background %r is not four whole pixels within 0 to %d, none of them 0 or two of them 0" %
                         (background, RESOLVED - 1))
        if not lists["BkgROI"]:
            raise _error("the background cannot be written: BkgROI does not hold position %d" % position)
    if subtract is not None:
        if not isinstance(subtract, bool):
            raise _error("subtract is a truth value, not %r" % (subtract,))
        use = settings.get("useBS")
        if not (use is None or (isinstance(use, list) and not use) or lists["useBS"]):
            raise _error("subtract cannot be written: useBS does not hold position %d" % position)
    if low_resolution is not None and not (isinstance(low_resolution, (list, tuple)) and
                                           _low_resolution(low_resolution)):
        raise _error("the low_resolution range %r is not two whole pixels within 0 to %d, the first below the second" %
                     (low_resolution, ACROSS - 1))
    out, wrote = copy.deepcopy(settings), False
    if peak is not None and tuple(peak) != now.peak:
        out["RB_Ymin"][position - 1], out["RB_Ymax"][position - 1] = int(peak[0]), int(peak[1])
        wrote = True
    if background is not None and tuple(background) != now.background:
        out["BkgROI"][position - 1] = [int(value) for value in background]
        wrote = True
    if subtract is not None and subtract != now.subtract:
        if not out.get("useBS"):
            out["useBS"] = [1] * len(runs)
        out["useBS"][position - 1] = 1 if subtract else 0
        wrote = True
    if low_resolution is not None and tuple(low_resolution) != now.low_resolution:
        out["data_x_range"] = [int(low_resolution[0]), int(low_resolution[1])]
        wrote = True
    return out, wrote


def said(run, position, count, bands):
    """B9: the sentence of a run's bands, at INFO."""
    if bands.peak is not None:
        peak = "peak %d to %d" % bands.peak
    else:
        peak = ("peak not shown (RB_Ymin and RB_Ymax hold no two whole pixels within 0 to %d at this position, the "
                "first below the second)" % (RESOLVED - 1))
    four = bounds(bands.background, bands.peak)
    if four is not None:
        background = "background %d to %d and %d to %d" % four
    elif bands.background is None:
        background = ("background not shown (BkgROI holds no four whole pixels within 0 to %d at this position, none "
                      "of them 0 or two of them 0)" % (RESOLVED - 1))
    else:
        background = "background not shown (it lies against the peak band, which is not shown)"
    if bands.subtract is None:
        background += ", useBS at this position is neither a truth value nor a whole number"
    else:
        background += ", subtracted" if bands.subtract else ", not subtracted"
    if bands.low_resolution is not None:
        low = "low-resolution range %d to %d, one for the sequence" % bands.low_resolution
    else:
        low = ("low-resolution range not shown (data_x_range holds no two whole pixels within 0 to %d, the first "
               "below the second)" % (ACROSS - 1))
    return "LIQREF run %s, position %d of %d: %s." % (run, position, count, "; ".join((peak, background, low)))
