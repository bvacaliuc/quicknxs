"""What is left out of a LIQREF reduction and why, the reduction of what reduces, and the sentences (K12, B1 to B4).

B1. ``background_refusal(settings, position)``: None, or why the position is left out before the library is called: a
background of four numbers, subtraction on, that holds one, three or four zeros (the library fails on them with a
message that names nothing), or two zeros and one band that does not reach beyond the peak on both sides (the library
would put the peak's two ends where the zeros are and take the peak's own pixels as background).

B2. ``reduce_what_reduces(reduce, recipe, unknown=(), limit=None)``: an ``Outcome``. The names of ``unknown`` the
settings hold are taken out of a copy of the recipe; each position B1 refuses is left out (its run None in the runs and
in the settings' RBnum, where they hold it); ``reduce`` is called on a copy, and where it fails with K2's error naming
a run that stands at exactly one position of more than one, that position is left out and ``reduce`` called again.
Nothing reads an error's words.

B3. After a failure that names no run, with ``Normalize`` the truth value True, position 1 held and ``limit`` a number:
``reduce`` once more without normalization; where the first angle's mean R at and below ``limit`` is not above 0, the
outcome's ``cause`` is ``(limit, mean)``. The error stays the first one.

B4. The sentences: ``said_dropped``, ``said_failed``, ``said_left_out``, ``said_reduced``. Each gives text and changes
nothing.

No Qt, no library, no numpy and no pyplot are imported here.
"""
import collections
import copy

from quicknxs.liqref import bands, sequence
from quicknxs.liqref.adapter import LiqrefError

Left = collections.namedtuple("Left", ["position", "run", "reason"])
Outcome = collections.namedtuple("Outcome", ["result", "error", "left", "dropped", "cause"])


def _entry(settings, name, position):
    values = settings.get(name)
    if isinstance(values, list) and len(values) >= position:
        return values[position - 1]
    return None


def background_refusal(settings, position):
    """B1: None, or the reason why ``position`` (from 1) of ``settings`` is left out. The settings are not changed."""
    entry = _entry(settings, "BkgROI", position)
    if not isinstance(entry, (list, tuple)) or len(entry) != 4 or not all(sequence.number(value) for value in entry):
        return None
    if bands.read(settings, position).subtract is not True:
        return None
    zeros = sum(1 for value in entry if value == 0)
    if zeros in (1, 3, 4):
        return "its background holds %d zero%s, and the library takes a background with no zero or with two" % (
            zeros, "" if zeros == 1 else "s")
    if zeros != 2:
        return None
    low, high = _entry(settings, "RB_Ymin", position), _entry(settings, "RB_Ymax", position)
    if not (sequence.number(low) and sequence.number(high) and low < high):
        return None
    first, second = sorted(value for value in entry if value != 0)
    if first < low and second > high:
        return None
    return ("its background is one band, %s to %s, that does not reach beyond the peak (%s to %s) on both sides: the "
            "library would take pixels of the peak as background" % (sequence.text(first), sequence.text(second),
                                                                     sequence.text(low), sequence.text(high)))


def _leave_out(work, position):
    """None at ``position`` in the copy: in its runs, and in its settings' RBnum where they hold it as a list or a tuple
    with an entry there (the entry made None, a tuple made a list); an RBnum of another shape is left as it is (the
    amendment at the build, A-155: K2's adapter refuses a recipe whose RBnum is not its runs)."""
    work.runs[position - 1] = None
    held = work.settings.get("RBnum") if isinstance(work.settings, dict) else None
    if isinstance(held, (list, tuple)) and len(held) >= position:
        held = list(held)
        held[position - 1] = None
        work.settings["RBnum"] = held


def _held(runs):
    return [run for run in runs if run is not None]


def reduce_what_reduces(reduce, recipe, unknown=(), limit=None):
    """B2 and B3: the Outcome of reducing what of ``recipe`` reduces, by ``reduce`` (a function of a recipe). The recipe
    given is not changed; every call is given a copy; an interrupt or an exit passes through."""
    work = copy.deepcopy(recipe)
    settings = work.settings if isinstance(work.settings, dict) else {}
    dropped = tuple(name for name in unknown if name in settings)
    for name in dropped:
        del settings[name]
    left = []
    for position, run in enumerate(work.runs, 1):
        if run is None:
            continue
        reason = background_refusal(settings, position)
        if reason is not None:
            left.append(Left(position, run, reason))
            _leave_out(work, position)
    result, error = None, None
    if left and not _held(work.runs):
        error = LiqrefError("no angle is left to reduce")
    else:
        while True:
            try:
                result = reduce(copy.deepcopy(work))
                break
            except Exception as failure:  # noqa: BLE001 -- K2's error or another; an interrupt passes through
                positions = [position for position, run in enumerate(work.runs, 1)
                             if failure_run(failure) is not None and run == failure_run(failure)]
                if len(positions) == 1 and len(_held(work.runs)) > 1:
                    left.append(Left(positions[0], work.runs[positions[0] - 1], failure.message))
                    _leave_out(work, positions[0])
                    continue
                error = failure
                break
    cause = _cause(reduce, work, error, limit)
    return Outcome(result, error, tuple(sorted(left, key=lambda one: one.position)), dropped, cause)


def failure_run(error):
    """The run K2's error carries; None for any other error."""
    return error.run if isinstance(error, LiqrefError) else None


def _cause(reduce, work, error, limit):
    """B3: ``(limit, mean)`` where the first angle's mean R at and below ``limit`` is not above 0; otherwise None."""
    if error is None or failure_run(error) is not None or not isinstance(work.settings, dict) or \
            work.settings.get("Normalize") is not True or \
            not work.runs or work.runs[0] is None or not sequence.number(limit):
        return None
    once_more = copy.deepcopy(work)
    once_more.settings["Normalize"] = False
    try:
        result = reduce(once_more)
    except Exception:  # noqa: BLE001 -- no cause
        return None
    angle = next((angle for angle in result.angles if angle.position == 1), None)
    if angle is None:
        return None
    values = [float(r) for q, r in zip(angle.Q, angle.R) if q <= limit]
    if not values:
        return None
    mean = sum(values) / len(values)
    return (limit, mean) if not mean > 0 else None


def said_dropped(dropped):
    """B4: the sentence of the settings not given to the library; None for none."""
    if not dropped:
        return None
    if len(dropped) == 1:
        return "the setting %s is not a setting of this library and was not given to it" % dropped[0]
    return "the settings %s and %s are not settings of this library and were not given to it" % (
        ", ".join(dropped[:-1]), dropped[-1])


def _positions(left):
    return "; ".join("position %d (run %s): %s" % (one.position, one.run, one.reason) for one in left)


def _joined(parts):
    parts = [part for part in parts if part]
    return "; ".join(parts) if parts else None


def said_failed(outcome):
    """B4: the sentence of an outcome with an error."""
    error = outcome.error
    message = "%s: %s" % (type(error).__name__, error)
    if outcome.cause is not None:
        limit, mean = outcome.cause
        first = ("the reduction of the sequence failed: with normalization on, the mean of the first angle at and "
                 "below the normalization limit %s is %.4g, not above 0, and normalization divides by it (the "
                 "library's message: %s)" % (sequence.text(limit), mean, message))
    else:
        first = "the reduction of the sequence failed: %s" % message
    return _joined([first, "left out before it: " + _positions(outcome.left) if outcome.left else None,
                    said_dropped(outcome.dropped)])


def said_left_out(outcome, position, count):
    """B4: the sentence of the run of ``position``, left out while others have curves."""
    one = next(one for one in outcome.left if one.position == position)
    return _joined(["run %s (position %d of %d) is left out of the reduction: %s" % (one.run, position, count,
                                                                                     one.reason),
                    said_dropped(outcome.dropped)])


def said_reduced(outcome, settings, not_a_number=None):
    """B4: the sentence of an angle that has a curve; None where nothing applies."""
    parts = []
    if not_a_number is not None:
        limit, lowest = not_a_number
        parts.append("with normalization on, the first angle's curve is not a number: the normalization limit is %s "
                     "and the angle's lowest Q is %.4g (normalization divides by the mean of the points at and below "
                     "the limit)" % ("not a number above 0" if limit is None else sequence.text(limit), lowest))
    if outcome.left:
        parts.append("left out of the reduction: " + _positions(outcome.left))
        first = min(one.position for one in outcome.left)
        angles = outcome.result.angles if outcome.result is not None else ()
        if settings.get("AutoScale") is True and any(angle.position > first for angle in angles):
            parts.append("scaling between angles skips what is left out")
        if settings.get("Normalize") is True and first == 1:
            parts.append("nothing is normalized, as normalization acts on position 1")
    parts.append(said_dropped(outcome.dropped))
    return _joined(parts)
