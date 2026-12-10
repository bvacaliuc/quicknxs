"""What a LIQREF sequence holds for each angle, a change of one setting of an angle, and the three changes of the
sequence's shape (K7, B1 to B3). No Qt, no numpy, no pyplot at import; the library's list of methods is read at a call,
through K1's copy.

The library reads twelve settings by the run's index (``BY_POSITION``). A setting is **absent** where the settings do
not hold it, or hold None or an empty list: the library's default stands at every position. ``rows(runs, settings)``
gives one ``Row`` for each position: its run, and eight members, each a value or None ("not taken"): ``beam`` (one file
name), ``peak``, ``background``, ``subtract`` (K9's ``bands.read``), ``tof`` (two numbers, the first 0 or more and below
the second), ``method`` (one of the library's choices, lowered), ``shift`` and ``scale`` (numbers). ``changed`` writes
one member of one angle; ``removed``, ``moved`` and ``added`` change the sequence's shape. Each gives new objects, the
arguments not changed, as a whole or not at all; each refusal is K2's error. ``text`` and ``typed`` go between a number
and a table cell's text.
"""
import collections
import copy
import math

BY_POSITION = ("DBname", "RB_Ymin", "RB_Ymax", "BkgROI", "useBS", "ThetaShift", "ScaleFactor", "tof_min", "tof_max",
               "method_per_run", "LambdaMin", "LambdaMax")
MEMBERS = ("run", "beam", "peak", "background", "subtract", "tof", "method", "shift", "scale")
DEFAULTS = {"tof_min": 0, "tof_max": 100000, "ThetaShift": 0, "ScaleFactor": 1}
Row = collections.namedtuple("Row", ("position", "run") + MEMBERS[1:])

_ABSENT, _NOT_HELD = object(), object()


def _error(text):
    from quicknxs.liqref.adapter import LiqrefError

    return LiqrefError(text)


def methods():
    """The library's choices of a method, lowered, in its order (read at the call, through K1's copy)."""
    import quicknxs.liqref_engine  # noqa: F401 -- the library's copy, as `lr_reduction`
    from lr_reduction import reduction_choices

    return tuple(choice.lower() for choice in reduction_choices.METHOD_CHOICES)


def number(value):
    """An int or a float that is finite; a truth value is none."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _name(value):
    return isinstance(value, str) and value not in ("", ".", "..") and not any(sign in value for sign in "/\\\0")


def absent(settings, name):
    value = settings.get(name)
    return value is None or (isinstance(value, list) and not value)


def _entry(settings, name, position):
    """The entry at ``position`` of the setting ``name``; _ABSENT where it is absent; _NOT_HELD where it is a list that
    does not hold the position, or is no list."""
    if absent(settings, name):
        return _ABSENT
    values = settings[name]
    if isinstance(values, list) and len(values) >= position:
        return values[position - 1]
    return _NOT_HELD


def _one_for_all(settings, runs):
    values = settings.get("method_per_run")
    return isinstance(values, list) and len(values) == 1 and len(runs) > 1


def _number_entry(settings, name, position):
    value = _entry(settings, name, position)
    if value is _ABSENT:
        return DEFAULTS[name]
    return value if value is not _NOT_HELD and number(value) else None


def _tof(settings, position):
    lo, hi = (_entry(settings, name, position) for name in ("tof_min", "tof_max"))
    lo = DEFAULTS["tof_min"] if lo is _ABSENT else lo
    hi = DEFAULTS["tof_max"] if hi is _ABSENT else hi
    if lo is _NOT_HELD or hi is _NOT_HELD or not (number(lo) and number(hi) and 0 <= lo < hi):
        return None
    return lo, hi


def _method(settings, runs, position):
    if absent(settings, "method_per_run"):
        return "meantheta"
    value = settings["method_per_run"][0] if _one_for_all(settings, runs) else _entry(settings, "method_per_run",
                                                                                     position)
    if isinstance(value, str) and value.lower() in methods():
        return value.lower()
    return None


def rows(runs, settings):
    """B1: one Row for each position 1 to len(runs)."""
    from quicknxs.liqref import bands

    found = []
    for position, run in enumerate(runs, 1):
        held = bands.read(settings, position)
        beam = _entry(settings, "DBname", position)
        found.append(Row(position, run, beam if _name(beam) else None, held.peak, held.background, held.subtract,
                         _tof(settings, position), _method(settings, runs, position),
                         _number_entry(settings, "ThetaShift", position),
                         _number_entry(settings, "ScaleFactor", position)))
    return tuple(found)


def _position(runs, position):
    if isinstance(position, bool) or not isinstance(position, int) or not 1 <= position <= len(runs):
        raise _error("%r is not a position of the sequence (1 to %d)" % (position, len(runs)))


def _run(runs, value, position=None):
    """A run that comes into the sequence: a whole number of 1 or more, not the run of another position."""
    from quicknxs.liqref import bands

    if not (bands.whole(value) and value >= 1):
        raise _error("a run is a whole number of 1 or more, not %r" % (value,))
    for other, run in enumerate(runs, 1):
        if other != position and run == value:
            raise _error("run %d is already position %d of the sequence" % (int(value), other))
    return int(value)


def _whole(settings, name, runs):
    """An absent list made whole before it is written: the library's default for every run; method_per_run absent,
    meantheta for every run, and of one entry with more runs, that entry for every run, as held."""
    if name == "method_per_run":
        if absent(settings, name):
            settings[name] = ["meantheta"] * len(runs)
        elif _one_for_all(settings, runs):
            settings[name] = [settings[name][0]] * len(runs)
    elif absent(settings, name):
        settings[name] = [DEFAULTS[name]] * len(runs)


def _holds(settings, name, position):
    values = settings.get(name)
    if not (isinstance(values, list) and len(values) >= position):
        raise _error("%s does not hold position %d" % (name, position))


def changed(runs, settings, position, member, value):
    """B2: (runs, settings, wrote), new objects; one member of the angle at ``position`` changed, as a whole or not at
    all; a value equal to what ``rows`` gives now writes nothing."""
    from quicknxs.liqref import bands

    _position(runs, position)
    if member not in MEMBERS:
        raise _error("%r is not a setting of an angle" % (member,))
    runs, settings = list(runs), copy.deepcopy(settings)
    now = rows(runs, settings)[position - 1]
    if member in ("peak", "background", "subtract"):
        written, wrote = bands.changed(settings, position, runs, **{member: value})
        return runs, (written if wrote else settings), wrote
    if member == "run":
        value = _run(runs, value, position)
        if value == now.run:
            return runs, settings, False
        runs[position - 1] = value
        return runs, settings, True
    if member == "beam":
        if not _name(value):
            raise _error("a direct beam is one file name, not %r" % (value,))
        names = ("DBname",)
    elif member == "tof":
        if not (isinstance(value, (tuple, list)) and len(value) == 2 and number(value[0]) and number(value[1]) and
                0 <= value[0] < value[1]):
            raise _error("a time-of-flight range is two numbers, the first 0 or more and below the second, not %r" % (
                value,))
        value, names = tuple(value), ("tof_min", "tof_max")
    elif member == "method":
        if not (isinstance(value, str) and value.lower() in methods()):
            raise _error("a method is one of %s, not %r" % (", ".join(methods()), value))
        value, names = value.lower(), ("method_per_run",)
    elif member == "shift":
        if not number(value):
            raise _error("an angle offset is a number, not %r" % (value,))
        names = ("ThetaShift",)
    else:
        if not (number(value) and value > 0):
            raise _error("a scale factor is a number above 0, not %r" % (value,))
        names = ("ScaleFactor",)
    for name in names:  # each list to be written holds the position, or is made whole first
        made_whole = (name in DEFAULTS or name == "method_per_run") and absent(settings, name)
        if not (made_whole or (name == "method_per_run" and _one_for_all(settings, runs))):
            _holds(settings, name, position)
    if value == getattr(now, member):
        return runs, settings, False
    for name in names:
        _whole(settings, name, runs)
    if member == "tof":
        settings["tof_min"][position - 1], settings["tof_max"][position - 1] = value
    else:
        settings[names[0]][position - 1] = value
    return runs, settings, True


def _shapes(runs, settings):
    """Each setting of BY_POSITION: absent, one for all, or holding; else K2's error, naming it. The holding ones."""
    holding = []
    for name in BY_POSITION:
        if absent(settings, name) or (name == "method_per_run" and _one_for_all(settings, runs)):
            continue
        values = settings[name]
        if not isinstance(values, list):
            raise _error("%s is not a list, so the sequence's shape is not changed" % name)
        if len(values) < len(runs):
            raise _error("%s holds %d entries for %d runs, so the sequence's shape is not changed" % (
                name, len(values), len(runs)))
        holding.append(name)
    return holding


def removed(runs, settings, position):
    """B3: (runs, settings), the position's entry taken out of the runs and of each holding list; a tail moves down."""
    _position(runs, position)
    if len(runs) == 1:
        raise _error("the sequence's only angle is not removed")
    holding = _shapes(runs, settings)
    runs, settings = list(runs), copy.deepcopy(settings)
    del runs[position - 1]
    for name in holding:
        del settings[name][position - 1]
    return runs, settings


def moved(runs, settings, position, to):
    """B3: (runs, settings, wrote), the runs' entry taken out and put in at ``to``, and the same among the first entries
    of each holding list; a tail stays where it is."""
    _position(runs, position)
    _position(runs, to)
    holding = _shapes(runs, settings)
    runs, settings = list(runs), copy.deepcopy(settings)
    if position == to:
        return runs, settings, False
    count = len(runs)
    runs.insert(to - 1, runs.pop(position - 1))
    for name in holding:
        first, tail = settings[name][:count], settings[name][count:]
        first.insert(to - 1, first.pop(position - 1))
        settings[name] = first + tail
    return runs, settings, True


def added(runs, settings, run):
    """B3: (runs, settings, own, copied), ``run`` at a new last position. A holding list that has an entry there keeps
    it (``own``); one that ends with the runs gets a copy of the entry of the position before (``copied``)."""
    run = _run(runs, run)
    holding = _shapes(runs, settings)
    count, own, copied = len(runs), [], []
    runs, settings = list(runs) + [run], copy.deepcopy(settings)
    for name in holding:
        if len(settings[name]) > count:
            own.append(name)
        else:
            settings[name].append(copy.deepcopy(settings[name][count - 1]))
            copied.append(name)
    return runs, settings, tuple(own), tuple(copied)


def text(value):
    """A number's text in a cell: the shortest that reads back to it (``str`` of a whole number, ``repr`` of a
    decimal); None is the empty text."""
    if value is None:
        return ""
    if isinstance(value, float):
        return repr(value)
    return str(value)


def typed(cell):
    """A typed cell's number: its text without its outer spaces, a whole number where it is one, else a decimal that is
    finite; else K2's error."""
    stripped = cell.strip()
    try:
        return int(stripped)
    except ValueError:
        pass
    try:
        value = float(stripped)
    except ValueError:
        value = None
    if value is None or not math.isfinite(value):
        raise _error("%r is not a number" % (stripped,))
    return value
