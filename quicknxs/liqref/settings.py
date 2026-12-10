"""What a LIQREF sequence holds for itself, a change of one of its settings, and the texts between a setting and the
window's panel (K8, B1 to B3). No Qt, no numpy, no pyplot at import; the library's defaults and choices are read at a
call, through K1's copy.

Nine members, each the library's setting or settings it stands for: ``angles`` (``useCalcTheta``), ``normalize``
(``Normalize``), ``limit`` (``Qnorm``), ``autoscale`` (``AutoScale``), ``qbin`` (``dqbin``), ``resolution``
(``DetResFn``), ``width`` (``DetSigma``), ``wavelength`` (``LambdaMin`` and ``LambdaMax``) and ``timebin``
(``tof_bin``). A setting **as held** is the settings' own where they hold its name, and the library's default where they
do not. ``read`` gives each member, or None where the settings hold no value of it that the window takes; ``changed``
writes one, as a whole or not at all, an equal value writing nothing, and a bin that would make more than ``MOST``
points of Q or time bins of an angle refused; ``choices``, ``typed``, ``text`` and ``said`` go between a member and the
panel and the window's sentence.
"""
import collections
import copy
import math

from quicknxs.liqref import sequence

MEMBERS = ("angles", "normalize", "limit", "autoscale", "qbin", "resolution", "width", "wavelength", "timebin")
NAMES = {"angles": "useCalcTheta", "normalize": "Normalize", "limit": "Qnorm", "autoscale": "AutoScale",
         "qbin": "dqbin", "resolution": "DetResFn", "width": "DetSigma", "timebin": "tof_bin"}
WORDS = {"angles": "calculated angles", "normalize": "normalization", "limit": "normalization limit",
         "autoscale": "scaling between angles", "qbin": "Q bin", "resolution": "detector resolution",
         "width": "detector resolution width", "wavelength": "wavelength limits", "timebin": "time bin"}
MOST = 50000  #: the most points of Q, and time bins of an angle, a bin may make (D-5)
Settings = collections.namedtuple("Settings", MEMBERS)


def _error(text):
    from quicknxs.liqref.adapter import LiqrefError

    return LiqrefError(text)


def _library():
    import quicknxs.liqref_engine  # noqa: F401 -- the library's copy, as `lr_reduction`
    from lr_reduction import reduction_choices
    from lr_reduction.nr_reduction_config import NRReductionConfig

    return vars(NRReductionConfig()), reduction_choices


def defaults():
    """The library's defaults, read from its configuration class."""
    return _library()[0]


def choices(member):
    """The entries of a member's choice: ``angles``: off, then the library's choices lowered, in its order;
    ``resolution``: the library's."""
    library = _library()[1]
    if member == "angles":
        return ("off",) + tuple(choice.lower() for choice in library.CALC_THETA_CHOICES)
    return tuple(library.DET_RES_CHOICES)


def _held(settings, name, held):
    return settings[name] if name in settings else held[name]


def _above(value):
    return sequence.number(value) and value > 0


def _wavelength(runs, settings):
    lows, highs = settings.get("LambdaMin"), settings.get("LambdaMax")
    if sequence.absent(settings, "LambdaMin") and sequence.absent(settings, "LambdaMax"):
        return "library"
    count = len(runs)
    if not (count and isinstance(lows, list) and isinstance(highs, list) and len(lows) >= count and
            len(highs) >= count):
        return None
    pairs = [(lows[i], highs[i]) for i in range(count)]
    if not all(sequence.number(low) and sequence.number(high) and 0 < low < high for low, high in pairs):
        return None
    return pairs[0] if all(pair == pairs[0] for pair in pairs) else "by angle"


def read(runs, settings):
    """B1: the nine members as the window takes them."""
    held = defaults()
    angles = _held(settings, "useCalcTheta", held)
    if angles is False or angles is None:
        angles = "off"
    elif angles is True:
        angles = "detector_angle"
    elif not (isinstance(angles, str) and angles.lower() in choices("angles")[1:]):
        angles = None
    else:
        angles = angles.lower()
    normalize, autoscale = (_held(settings, name, held) for name in ("Normalize", "AutoScale"))
    limit, width, timebin = (_held(settings, name, held) for name in ("Qnorm", "DetSigma", "tof_bin"))
    qbin, qmin, qmax = (_held(settings, name, held) for name in ("dqbin", "qmin", "qmax"))
    resolution = _held(settings, "DetResFn", held)
    return Settings(angles,
                    normalize if isinstance(normalize, bool) else None,
                    limit if _above(limit) else None,
                    autoscale if isinstance(autoscale, bool) else None,
                    qbin if _above(qbin) and sequence.number(qmin) and sequence.number(qmax) and 0 < qmin < qmax
                    else None,
                    resolution if isinstance(resolution, str) and resolution in choices("resolution") else None,
                    width if _above(width) else None,
                    _wavelength(runs, settings),
                    timebin if _above(timebin) else None)


def _pair_text(value):
    if isinstance(value, (tuple, list)) and len(value) == 2:
        return "%s to %s" % tuple(sequence.text(number) if sequence.number(number) else repr(number)
                                  for number in value)
    return repr(value)


def _checked(runs, settings, member, value, now):
    """The value a change takes, or K2's error with the text of B2."""
    if member == "angles":
        options = choices("angles")
        if not (isinstance(value, str) and value in options):
            raise _error("calculated angles are %s or %s, not %r" % (", ".join(options[:-1]), options[-1], value))
        return value
    if member in ("normalize", "autoscale"):
        if not isinstance(value, bool):
            raise _error("%s is on or off, not %r" % (WORDS[member], value))
        return value
    if member in ("limit", "qbin", "width", "timebin"):
        if not _above(value):
            article = {"limit": "a normalization limit", "qbin": "a Q bin", "width": "a detector resolution width",
                       "timebin": "a time bin"}[member]
            raise _error("%s is a number above 0, not %r" % (article, value))
        return value
    if member == "resolution":
        options = choices("resolution")
        if value not in options:
            raise _error("a detector resolution is %s, not %r" % (" or ".join(options), value))
        return value
    if value == "library":
        return value
    if value == "by angle":
        if now != "by angle":
            raise _error("wavelength limits by angle are not typed here")
        return value
    if not (isinstance(value, (tuple, list)) and len(value) == 2 and all(sequence.number(v) for v in value) and
            0 < value[0] < value[1]):
        raise _error("wavelength limits are two numbers, the first above 0 and below the second, not %s" %
                     _pair_text(value))
    return tuple(value)


def _counted(runs, settings, member, value):
    """The two counts of B2, asked of a value that would be written."""
    held = defaults()
    if member == "qbin":
        qmin, qmax = _held(settings, "qmin", held), _held(settings, "qmax", held)
        points = int(math.floor(math.log(qmax / qmin) / math.log(1 + value))) + 2
        if points > MOST:
            raise _error("a Q bin of %s would make %d points of Q (at most %d)" % (sequence.text(value), points, MOST))
    elif member == "timebin":
        worst = None
        for row in sequence.rows(list(runs), settings):
            if row.tof is not None:
                bins = int(math.ceil((row.tof[1] - row.tof[0]) / value))
                if worst is None or bins > worst[0]:
                    worst = (bins, row.position)
        if worst is not None and worst[0] > MOST:
            raise _error("a time bin of %s would make %d time bins at position %d (at most %d)" % (
                sequence.text(value), worst[0], worst[1], MOST))


def changed(runs, settings, member, value):
    """B2: (settings, wrote); new objects, the arguments not changed, as a whole or not at all."""
    if member not in MEMBERS:
        raise _error("%r is not a setting of the sequence" % (member,))
    now = getattr(read(runs, settings), member)
    if now is None:
        raise _error("the sequence's settings hold no %s the window takes" % WORDS[member])
    value = _checked(runs, settings, member, value, now)
    if value == now:
        return settings, False
    _counted(runs, settings, member, value)
    settings = copy.deepcopy(settings)
    if member == "angles":
        settings["useCalcTheta"] = False if value == "off" else value
    elif member == "wavelength":
        if value == "library":
            settings["LambdaMin"], settings["LambdaMax"] = None, None
        else:
            for name, number in zip(("LambdaMin", "LambdaMax"), value):
                if sequence.absent(settings, name):
                    settings[name] = [number] * len(runs)
                else:
                    settings[name][:len(runs)] = [number] * len(runs)
    else:
        settings[NAMES[member]] = value
    return settings, True


def typed(member, cell):
    """A field's text as a member's value: a number by K7's ``sequence.typed``; the wavelength limits: the empty text
    is "library", ``by angle`` is "by angle", two numbers with the word ``to`` between them the pair."""
    if member != "wavelength":
        return sequence.typed(cell)
    stripped = cell.strip()
    if stripped == "":
        return "library"
    if stripped == "by angle":
        return "by angle"
    parts = stripped.split()
    if len(parts) == 3 and parts[1] == "to":
        try:
            return sequence.typed(parts[0]), sequence.typed(parts[2])
        except Exception:  # noqa: BLE001 -- K2's error of a part: the whole text is refused below
            pass
    raise _error("%r is not two numbers with the word to between them, as 3 to 8" % (stripped,))


def text(member, value):
    """A member's value as its field shows it."""
    if value is None or value == "library":
        return ""
    if value == "by angle":
        return "by angle"
    if isinstance(value, (tuple, list)):
        return "%s to %s" % tuple(sequence.text(number) for number in value)
    return sequence.text(value)


def _said_value(member, value):
    if isinstance(value, bool):
        return "on" if value else "off"
    if value == "library":
        return "left to the library"
    if isinstance(value, str):
        return value
    return text(member, value)


def said(runs, member, before, after):
    """B3: the sentence of a change of the sequence's settings."""
    count = len(runs)
    return "LIQREF sequence of %d %s: %s %s -> %s." % (count, "angle" if count == 1 else "angles", WORDS[member],
                                                       _said_value(member, before), _said_value(member, after))
