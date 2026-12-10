"""The model that holds a LIQREF sequence for the window (K20, B2, B3). No Qt, no library, no pyplot at import.

``Model(reduce=None)`` holds one recipe (K2's ``Recipe``, a deep copy) and reduces it through K2's ``reduce_recipe``
(or the ``reduce`` given), keeping what came -- a ``Result`` or K2's error -- until the recipe changes. Two recipes
are the same when their runs, experiment and two directories are equal and their settings are equal key by key, each
value of the same type as well as equal, through lists and dictionaries: a recipe that differs in a type alone is
another recipe (reducing once too often is safe, once too seldom is not). ``curve(run)`` gives the
``LiqrefReflectivity`` of the first position of the sequence that holds ``run``, and does not raise for a run: with no
recipe, a run the sequence does not hold, a run that is not an integer, or a reduction that failed (K2's error, or an
error of another type: each is kept as a result is; an interrupt or an exit of the interpreter passes through, and
nothing is kept for it), it gives a result with no points and a sentence that says which. ``open(...)`` opens a reduced
file with K4's reader and makes its recipe the model's; if the reader refuses, the model is what it was.

For the window's drawing (K10): ``pending`` says that the next ``result()`` will reduce (a recipe kept and nothing
kept for it); ``curves()`` gives one LIQREF result for each angle, ``combined()`` the combined curve's arrays as
copies; ``open`` also reads the opened file's data block, and ``opened_curve`` (its first four columns) or
``opened_said`` (why it was not read) hold what came of it: a file whose curve cannot be read still opens.

For the window's "Load Extraction" (K11): ``open_file(path)`` opens a reduced file of the new workflow as a whole or
not at all, with the directories ``Model(directories=...)`` gives for the header's experiment, or the library's own
(``adapter.default_directories``); the reads of one open, the reader's and the data block's, are held to one file by
the four numbers of its status (device, inode, size, time of modification): a file changed while it was opened is
refused, and the model is what it was.

``LiqrefReflectivity`` is what a reader of the curve needs and no more: ``Q``, ``R``, ``dR``, ``dQ`` (copies, in the
library's order), ``options`` (a dictionary of its own: ``Reflectivity.DEFAULT_OPTIONS`` with their defaults, and
``number``, ``P0``, ``PN``, ``scale`` and ``normalization`` set), ``said`` (None, or why there are no points),
``origin`` and ``read_options`` (the dataset's, put on by the seam, ``quicknxs/results.py``). Each of the old engine's
inner arrays raises ``NotAvailable``, an ``AttributeError``, whose text is the sentence for "inner arrays".
``NOT_AVAILABLE`` is the closed list of the sentences, by key, of what the window does not do for LIQREF.

Unlike the package's other modules, a ``Model`` holds state: one recipe and what its reduction gave.
"""
import copy
import os

from quicknxs.liqref.adapter import LiqrefError

NOT_AVAILABLE = {
    "cut points": "Cutting points is not available for LIQREF: the library trims the curve by its own settings.",
    "direct beam from a run": "A direct beam from a run is not available for LIQREF: LIQREF's direct beam is a file "
                              "for each angle.",
    "total reflection": "Normalizing to total reflection is not available for LIQREF: the library scales the angles "
                        "itself.",
    "reduction table": "The reduction table is not available for LIQREF without an open sequence: open a sequence's "
                       "reduced file with Load Extraction first; Keep Item in List then adds the run looked at as an "
                       "angle.",
    "automatic sequence": "The automatic sequence is not available for LIQREF: it reads the old engine's angle.",
    "automatic extraction": "Automatic extraction is not available for LIQREF: it reads the old engine's angle.",
    "raw export": "Exporting the raw data is not available for LIQREF: it reads the old engine's inner arrays.",
    "advanced background": "The advanced background is not available for LIQREF: it reads the old engine's inner "
                           "arrays.",
    "raw comparison": "The raw comparison is not available for LIQREF: it reads the old engine's inner arrays.",
    "GISANS": "GISANS is not available for LIQREF.",
    "normalized image": "The normalized image is not available for LIQREF: it reads the direct beam's raw spectrum; "
                        "the image is drawn without the normalization.",
    "automatic regions": "The automatic search for the peak and the regions is not available for LIQREF: a LIQREF "
                         "run's bands are its sequence's settings; for a run of no sequence the band widgets are left "
                         "as they are.",
    "inner arrays": "The old engine's inner arrays are not available for LIQREF: the library gives Q, R, dR and dQ.",
}
INNER = ("ai", "lamda", "I", "dI", "BG", "dBG", "Rraw", "Iraw", "BGraw")


class NotAvailable(AttributeError):
    """What reading one of the old engine's inner arrays of a LIQREF result raises."""


def _copy(array):
    import numpy

    return numpy.array(array, dtype=float, copy=True)


class LiqrefReflectivity(object):
    """A LIQREF run's curve, as the library gave it (B3)."""

    def __init__(self, Q, R, dR, dQ, options, said=None):  # noqa: N803 -- the window's own names
        self.Q, self.R, self.dR, self.dQ = _copy(Q), _copy(R), _copy(dR), _copy(dQ)
        self.options, self.said = options, said
        self.origin, self.read_options = None, None

    def __getattr__(self, name):
        if name in INNER:
            raise NotAvailable(NOT_AVAILABLE["inner arrays"])
        raise AttributeError(name)


def _options(run, normalization):
    from quicknxs.qreduce import Reflectivity  # imported here: it imports quicknxs.config

    options = copy.deepcopy(dict(Reflectivity.DEFAULT_OPTIONS))
    options.update(number=str(run), P0=0, PN=0, scale=1.0, normalization=normalization)
    return options


def _empty(run, said):
    return LiqrefReflectivity([], [], [], [], _options(run, "none"), said)


def _numbers(status):
    """The four numbers of a file's status that tell one file and one writing of it from another (K11, B3)."""
    return status.st_dev, status.st_ino, status.st_size, status.st_mtime_ns


def _numbers_at(path):
    """The four numbers of what stands at ``path`` (``os.stat``, which opens nothing), or None where the look
    raises ``OSError`` (the reads then refuse in their own way)."""
    try:
        return _numbers(os.stat(path))
    except OSError:
        return None


def _data_block(path):
    """``(curve, None, numbers)``: the first four columns of the data lines of the file at ``path`` as ``Q``, ``R``,
    ``dR``, ``dQ``; or ``(None, why, numbers)`` where a data line has fewer than four columns or holds text that is no
    number, or there is no data line; ``numbers`` the four numbers of the status the file was read under. Where the
    read refuses: ``(None, why, None)`` (K10, B3; K11, B3). The file is read whole through the package's one reader of
    a file (K25) with K4's bound."""
    import numpy

    from quicknxs.liqref import files
    from quicknxs.liqref.adapter import Curve
    from quicknxs.liqref.reduced_file import FILE_BOUND

    try:
        content, status = files.read_regular(path, FILE_BOUND, "the file")
    except LiqrefError as error:
        return None, "the opened file's curve is not read: %s" % error, None
    numbers = _numbers(status)
    rows = []
    for number, line in enumerate(content.decode("utf-8", "replace").split("\n"), 1):
        fields = line.split()
        if not fields or line.lstrip().startswith("#"):
            continue
        if len(fields) < 4:
            return None, "the opened file's curve is not read: its line %d has %d columns, not four" % (
                number, len(fields)), numbers
        try:
            rows.append([float(field) for field in fields])
        except ValueError:
            return None, "the opened file's curve is not read: its line %d holds text that is no number" % number, \
                numbers
    if not rows:
        return None, "the opened file's curve is not read: it has no data line", numbers
    width = min(len(row) for row in rows)
    columns = numpy.array([row[:width] for row in rows], dtype=float)
    return Curve(*(columns[:, index].copy() for index in range(4))), None, numbers


def _equal(a, b):
    """Equal and of the same type, through lists, tuples and dictionaries."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_equal(a[key], b[key]) for key in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return a == b


def _same(a, b):
    return all(_equal(getattr(a, name), getattr(b, name)) for name in
               ("runs", "settings", "experiment", "raw_directory", "direct_beam_directory"))


class Model(object):
    """One LIQREF sequence and what its reduction gave (B2)."""

    def __init__(self, reduce=None, directories=None):
        self._reduce, self._recipe, self._kept, self.reductions = reduce, None, None, 0
        self._outcome = None  # K12: beside what is kept, what was left out and dropped (failures.Outcome)
        self.opened_curve, self.opened_said = None, None
        self._directories = directories  # a function of the experiment: (raw runs, direct beams); None: the library's

    def set_recipe(self, recipe):
        self._recipe = None if recipe is None else copy.deepcopy(recipe)
        self.opened_curve, self.opened_said = None, None

    @property
    def pending(self):
        """True where a recipe is kept and neither a result nor an error is kept for it: the next ``result()``
        reduces (K10, B1). It reduces nothing."""
        return self._recipe is not None and (self._kept is None or not _same(self._kept[0], self._recipe))

    def will_reduce(self, run):
        """True where asking ``curve(run)`` now would reduce: the model is ``pending`` and ``run`` is a position's run
        of the sequence, as ``curve`` decides it (``_position``). It reduces nothing (K10 v2, B1)."""
        return self.pending and self._position(run) is not None

    def _position(self, run):
        """The first position of the kept recipe's sequence that holds ``run``, or None: no recipe; ``run`` not a
        whole number (a truth value is none); the sequence does not hold it. ``curve`` and ``will_reduce`` both ask
        this, so that the two do not decide apart."""
        if self._recipe is None or isinstance(run, bool) or not isinstance(run, int):
            return None
        runs = list(self._recipe.runs)
        return runs.index(run) + 1 if run in runs else None

    def position(self, run):
        """The first position of the sequence that holds ``run``, as ``_position`` gives it, or None (K9, B5). It
        reduces nothing."""
        return self._position(run)

    def bands(self, run):
        """The bands of ``position(run)`` in the kept recipe's settings (``bands.read``); None where ``run`` is no run
        of the sequence, no recipe included (K9, B5). It reduces nothing and does not raise for a run."""
        from quicknxs.liqref import bands

        position = self._position(run)
        return None if position is None else bands.read(self._recipe.settings, position)

    def set_bands(self, run, peak=None, background=None, subtract=None, low_resolution=None):
        """Change the bands of the first position that holds ``run``, as a whole or not at all (K9, B5): each argument
        that is not None checked before anything is written (K2's error, naming it); one equal to what ``bands(run)``
        gives writes nothing. What is written is written into the kept recipe's settings, not through ``set_recipe``:
        ``opened_curve`` and ``opened_said`` stand, and nothing is reduced (the model is then ``pending``). Returns
        ``bands(run)`` as it then is."""
        from quicknxs.liqref import bands

        position = self._position(run)
        if position is None:
            raise LiqrefError("no sequence is open in the model" if self._recipe is None else
                              "%r is not a run of the sequence" % (run,))
        settings, wrote = bands.changed(self._recipe.settings, position, list(self._recipe.runs), peak, background,
                                        subtract, low_resolution)
        if wrote:
            self._recipe.settings = settings
        return self.bands(run)

    def _sequence(self):
        if self._recipe is None:
            raise LiqrefError("no sequence is open in the model")
        return self._recipe

    def _file_is_there(self, run):
        """A run that comes into the sequence has its file in the recipe's raw directory, as K2 reads it (K7, B4)."""
        from quicknxs.liqref import adapter

        path = adapter.raw_file(self._recipe.raw_directory, run)
        if not os.path.isfile(path):
            raise LiqrefError("run %d's file is not there: %s" % (run, path))

    def angles(self):
        """The kept recipe's rows, one for each position (``sequence.rows``); () with no recipe (K7, B4)."""
        from quicknxs.liqref import sequence

        if self._recipe is None:
            return ()
        return sequence.rows(list(self._recipe.runs), self._recipe.settings)

    def set_angle(self, position, member, value):
        """One setting of the angle at ``position`` changed (``sequence.changed``), written into the kept recipe as
        ``set_bands`` writes: refused or equal, the model is what it was; a run that comes in has its file. Nothing is
        reduced. Gives the position's row as it then is (K7, B4)."""
        from quicknxs.liqref import sequence

        recipe = self._sequence()
        runs, settings, wrote = sequence.changed(list(recipe.runs), recipe.settings, position, member, value)
        if wrote:
            if member == "run":
                self._file_is_there(runs[position - 1])
            recipe.runs, recipe.settings = runs, settings
        return self.angles()[position - 1]

    def add_run(self, run):
        """``run`` added as the sequence's last angle (``sequence.added``), its file there; gives (position, own,
        copied). Nothing is reduced (K7, B4)."""
        from quicknxs.liqref import sequence

        recipe = self._sequence()
        runs, settings, own, copied = sequence.added(list(recipe.runs), recipe.settings, run)
        self._file_is_there(runs[-1])
        recipe.runs, recipe.settings = runs, settings
        return len(runs), own, copied

    def remove_position(self, position):
        """The angle at ``position`` taken out (``sequence.removed``); gives its run. Nothing is reduced (K7, B4)."""
        from quicknxs.liqref import sequence

        recipe = self._sequence()
        run = list(recipe.runs)[position - 1] if isinstance(position, int) and not isinstance(position, bool) and \
            1 <= position <= len(recipe.runs) else None
        recipe.runs, recipe.settings = sequence.removed(list(recipe.runs), recipe.settings, position)
        return run

    def move_position(self, position, to):
        """The angle at ``position`` moved to ``to`` (``sequence.moved``); gives whether it wrote. Nothing is reduced
        (K7, B4)."""
        from quicknxs.liqref import sequence

        recipe = self._sequence()
        runs, settings, wrote = sequence.moved(list(recipe.runs), recipe.settings, position, to)
        if wrote:
            recipe.runs, recipe.settings = runs, settings
        return wrote

    def sequence_settings(self):
        """The sequence's own settings, ``settings.read`` of the kept recipe; None with no recipe. It reduces nothing
        (K8, B4)."""
        from quicknxs.liqref import settings

        if self._recipe is None:
            return None
        return settings.read(list(self._recipe.runs), self._recipe.settings)

    def set_sequence_setting(self, member, value):
        """One of the sequence's own settings changed (``settings.changed``), written into the kept recipe as
        ``set_bands`` writes: refused or equal, the model is what it was; nothing is reduced, and after a change the
        model is ``pending``. Gives ``sequence_settings()`` as it then is (K8, B4)."""
        from quicknxs.liqref import settings

        recipe = self._sequence()
        written, wrote = settings.changed(list(recipe.runs), recipe.settings, member, value)
        if wrote:
            recipe.settings = written
        return self.sequence_settings()

    def factors_used(self):
        """The factors the library used at the last reduction, one for each position: the kept result's ScaleFactor
        entry where it is a number, else None; None where no result is kept for the recipe as it is. It reduces
        nothing (K8, B4)."""
        from quicknxs.liqref import sequence

        if self._recipe is None or self.pending or isinstance(self._kept[1], Exception):
            return None
        factors = getattr(self._kept[1], "settings", None)
        factors = factors.get("ScaleFactor") if isinstance(factors, dict) else None
        return tuple(factors[i] if isinstance(factors, (list, tuple)) and len(factors) > i and
                     sequence.number(factors[i]) else None for i in range(len(self._recipe.runs)))

    def left_out(self):
        """The positions left out of the last reduction, with their runs and reasons (K12, B6): ``()`` with no recipe
        and while the model is pending. It reduces nothing."""
        if self._recipe is None or self.pending or self._outcome is None:
            return ()
        return self._outcome.left

    def dropped(self):
        """The settings not given to the library at the last reduction (K12, B6): ``()`` with no recipe and while the
        model is pending. It reduces nothing."""
        if self._recipe is None or self.pending or self._outcome is None:
            return ()
        return self._outcome.dropped

    @property
    def recipe(self):
        return copy.deepcopy(self._recipe)

    def open(self, path, raw_directory, direct_beam_directory, experiment=None):
        from quicknxs.liqref.reduced_file import open_reduced_file

        kept = _numbers_at(path)  # before the first read of the open (K11, B3)
        opened = open_reduced_file(path, raw_directory, direct_beam_directory, experiment)
        self._take(opened, path, kept)
        return opened

    def open_file(self, path):
        """Open a reduced file of the new workflow as a whole or not at all (K11, B4): None where the reader's own
        look does not take it (nothing else is read or looked at); else ``(opened, raw_file)``, K4's ``Opened`` and
        the path of the sequence's first run's file, the model holding the recipe, the directories asked for the
        header's experiment, and the file's curve. Each refusal is K2's error and leaves the model what it was. It
        reduces nothing: the model is then ``pending``."""
        from quicknxs.liqref import adapter, reduced_file

        kept = _numbers_at(path)
        looked = reduced_file.look(path)
        if looked is None:
            return None
        experiment = looked.experiment
        if experiment is None:
            raise LiqrefError("the file names no experiment, so the directories of its runs are not known")
        directories = self._directories or adapter.default_directories
        raw, beams = (os.fspath(place) for place in directories(experiment))
        for which, place in (("the raw runs", raw), ("the direct beams", beams)):
            if not os.path.isdir(place):
                raise LiqrefError("the directory of %s is not there: %s" % (which, place))
        opened = reduced_file.open_reduced_file(path, raw, beams, experiment)
        run = next((run for run in opened.recipe.runs if isinstance(run, int) and not isinstance(run, bool)), None)
        if run is None:
            raise LiqrefError("the sequence has no run that is a whole number")
        run_file = adapter.raw_file(raw, run)
        if not os.path.isfile(run_file):
            raise LiqrefError("the first run's file is not there: %s" % run_file)
        self._take(opened, path, kept)
        return opened, run_file

    def _take(self, opened, path, kept):
        """The data block read before the model is changed, and the four numbers of the status it was read under held
        to those ``kept`` before the first read (K11, B3); then the model takes the recipe and the curve."""
        curve, said, numbers = _data_block(path)
        if numbers is not None and numbers != kept:
            raise LiqrefError("the file changed while it was opened, so its recipe and its curve may be of two "
                              "writings: open it again")
        self.set_recipe(opened.recipe)
        self.opened_curve, self.opened_said = curve, said  # for looking; the open stands without it (K10, B3)

    def curves(self):
        """One LIQREF result for each angle of the kept result, in the positions' order, each as ``curve(run)``
        gives it; none with no recipe or a kept error. It reduces where ``result()`` would (K10, B1)."""
        if self._recipe is None:
            return []
        try:
            result = self.result()
        except Exception:  # noqa: BLE001 -- a kept error, of whichever type: no curves
            return []
        return [self.curve(angle.run) for angle in sorted(result.angles, key=lambda angle: angle.position)]

    def combined(self):
        """The kept result's combined curve, ``Q``, ``R``, ``dR``, ``dQ`` as copies; None with no recipe or a kept
        error. It reduces where ``result()`` would (K10, B1)."""
        from quicknxs.liqref.adapter import Curve

        if self._recipe is None:
            return None
        try:
            result = self.result()
        except Exception:  # noqa: BLE001 -- a kept error, of whichever type: no combined curve
            return None
        curve = result.combined
        return Curve(_copy(curve.Q), _copy(curve.R), _copy(curve.dR), _copy(curve.dQ))

    def forget(self):
        self._kept = None

    def result(self):
        """The kept Result for the model's recipe, reduced once; a kept error is raised again."""
        if self._recipe is None:
            raise LiqrefError("no sequence is open in the model")
        if self._kept is None or not _same(self._kept[0], self._recipe):
            from quicknxs.liqref import adapter, failures

            reduce = self._reduce
            if reduce is None:
                reduce = adapter.reduce_recipe

            def counted(recipe):
                self.reductions += 1
                return reduce(recipe)

            try:
                unknown = adapter.unknown_settings(self._recipe.settings)
                limit = self.sequence_settings().limit if self._recipe.settings.get("Normalize") is True else None
            except Exception as error:  # noqa: BLE001 -- the sequence's failure: kept and said; nothing reduced
                outcome = failures.Outcome(None, error, (), (), None)
            else:
                outcome = failures.reduce_what_reduces(counted, self._recipe, unknown, limit)
            self._kept = (copy.deepcopy(self._recipe), outcome.error if outcome.error is not None else outcome.result)
            self._outcome = outcome
        if isinstance(self._kept[1], Exception):
            raise self._kept[1]
        return self._kept[1]

    def curve(self, run):
        """The LIQREF result of the first position that holds ``run``; never raises for a run (B2)."""
        if isinstance(run, bool) or not isinstance(run, int):
            return _empty(run, "%r is not a run number" % (run,))
        if self._recipe is None:
            return _empty(run, "no sequence is open in the model for LIQREF run %s" % run)
        position = self._position(run)
        if position is None:
            return _empty(run, "run %s is not in the model's sequence" % run)
        from quicknxs.liqref import failures

        try:
            result = self.result()
        except Exception:  # noqa: BLE001 -- a kept error, of whichever type: no points and its sentence (K12, B4)
            return _empty(run, failures.said_failed(self._outcome))
        if any(one.position == position for one in self._outcome.left):
            return _empty(run, failures.said_left_out(self._outcome, position, len(self._recipe.runs)))
        angle = next((angle for angle in result.angles if angle.position == position), None)
        if angle is None:
            return _empty(run, "the reduction gave no curve for run %s" % run)
        names = self._recipe.settings.get("DBname")
        name = names[position - 1] if isinstance(names, list) and len(names) >= position else None
        not_a_number = (self.sequence_settings().limit, min(float(q) for q in angle.Q)) if \
            self._recipe.settings.get("Normalize") is True and position == 1 and len(angle.R) and not any(
                value == value and abs(value) != float("inf") for value in angle.R) else None
        return LiqrefReflectivity(angle.Q, angle.R, angle.dR, angle.dQ,
                                  _options(run, name if isinstance(name, str) and name else "none"),
                                  failures.said_reduced(self._outcome, self._recipe.settings, not_a_number))
