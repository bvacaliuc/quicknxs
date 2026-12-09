"""A direct beam made from runs (K14): the scientists' maker called in memory, and its file written only where the
caller says.

``make_direct_beam(runs, raw_directory, name=None, attenuation_file=None, flip_attenuators=False)`` makes a direct
beam from one run or from several runs of one angle with the library's maker (``Direct_Beam.create_db``), reached
through K1's copy under the library's own name, as K2's adapter reaches the library (``_library()``). It returns a
``Made``: K5's ``DirectBeam`` read from the maker's file, and what the making took and gave. ``save_direct_beam(made,
directory, name=None)`` writes that direct beam into a directory the caller names. Importing this module imports
neither Qt, nor ``quicknxs.config``, nor Mantid, nor the library, nor pyplot, and creates no file
(tests/liqref_beam_maker_test.py, T1).

B2. Refused before the library is reached, each as K2's error without a cause: no runs; a run that is not a whole
number above zero (an ``int``, or a value that gives one through ``operator.index``, and not a ``bool``); a run given
twice; no raw directory, or one that is not a directory; a run whose file ``REF_L_<run>.nxs.h5`` is not a file in it
(the run named; the directory is not listed); a name K5's rule for a name refuses; an attenuation file given that is
not a file. Such a refusal makes no scratch directory.

B3. Each run's detector angle is read with the library's own reader (``get_log_values``, its ``tthd``), once for each
run. The runs are of one angle when the largest and the smallest angle differ by no more than SAME_ANGLE; a difference
closer to that bound than ANGLE_TOLERANCE is at the bound. Otherwise the call is refused, with each run and its angle
in the order given (``run <number> at <angle to three decimals>``). An angle that is not a finite number is refused,
the run named. SAME_ANGLE is proposed, not confirmed by the scientists (RULE_STATUS).

B4. The maker is constructed with the raw directory, a scratch directory of this module's own and no experiment, and
called once: the runs as Python ints in the order given, a file name, no plot, the copy of the cadmium data (B5),
``flip_atten`` as given, the traces asked for, no experiment. The reading of the runs' logs and the maker's call are
made in one hold of K2's lock: a making waits for a reduction or another making in the process, and a reduction for
a making.

B5. The cadmium data: with no attenuation file given, the file the library's settings name for each run's start time
(``read_settings``, asked once for each run); runs that name more than one file are refused, each named. The file is
read once; a copy of the bytes read is written into the scratch directory and is what the maker is handed, so that
what was hashed is what the maker reads. A file that cannot be read is K2's error, the system's error its cause.

B6. The maker's file is read with K5's ``read_direct_beam``; the direct beam is that object with an origin of its own:
the name given, or ``DB_<run>.txt`` for one run and ``DB_<lowest run>-<highest run>.txt`` for several; no path and no
time; the SHA-1 and the size of the content, which is the maker's file byte for byte. The maker leaving no file, one
K5's reader refuses, or one whose direct pixel or detector angle is missing or not a finite number, is K2's error.

B7. A ``Made`` is plain data: the direct beam; the runs as given; the order the maker took them in, from its traces;
each run's angle; each run's trace (wavelength and intensity, copies); the cadmium record; ``flip_attenuators``; the
library's version and the copy's commit; what the library printed.

B8. An exception the library raises (in the reading of a run's logs, the run named, or in the maker) is K2's error
with the library's message and the exception as its cause; an interrupt or an exit of the interpreter passes through
unchanged. What the library prints is kept in the result and not on the caller's standard output; a figure the call
left is closed; the scratch directory is removed when the call returns, whichever way it returns.

B9. ``make_direct_beam`` creates, changes and removes no file in the raw directory, the working directory or the
cadmium file's directory. ``save_direct_beam`` writes the direct beam's content under its name, or under the name
given, the name used being one K5's rule takes, into a directory that exists, and returns the file's path. It puts the
whole file under the name or nothing (v2): the content goes to a file of a made-up name in that directory, which is
linked to the name; the made-up name is removed when the save ends and when it raises, so no part of a file is left
under the name and a second try succeeds once the cause is gone. It makes no directory and writes over nothing: a
file, a directory or a link of that name already there, or one that appears while the save runs, is refused. The
made-up file can stay if the process is ended during a save (inferred, not shown), or if the system refuses to remove
it; K2's error then names it (v3).
"""
import collections
import contextlib
import dataclasses
import hashlib
import io
import math
import operator
import os
import secrets
import shutil
import tempfile

from quicknxs.liqref import adapter
from quicknxs.liqref import direct_beam as beams
from quicknxs.liqref.adapter import LiqrefError

SAME_ANGLE = 0.01  # degrees: the step in which the maker's header writes the angle (B3)
ANGLE_TOLERANCE = 1e-9  # degrees: a difference closer to SAME_ANGLE than this is at the bound (B3)
RULE_STATUS = "SAME_ANGLE is proposed, not confirmed by the scientists (K14's plan, B3 and D-2)"
SETTING = "cd-attenuator-correction-file"  # the library's settings entry for the cadmium data (B5)

Library = collections.namedtuple("Library", "maker log_values settings version commit")


@dataclasses.dataclass(frozen=True)
class Attenuation:
    path: str
    sha1: str
    size: int
    given: bool


@dataclasses.dataclass(frozen=True, eq=False)
class Trace:
    run: int
    wavelength: object
    intensity: object


@dataclasses.dataclass(frozen=True, eq=False)
class Made:
    beam: object
    runs: tuple
    order: tuple
    angles: tuple
    traces: tuple
    attenuation: Attenuation
    flip_attenuators: bool
    version: str
    commit: str
    printed: str


def _library():
    """The library's maker, its reader of a run's logs, its reader of its settings, its version and the copy's
    commit, imported under the library's own name through K1's copy."""
    import quicknxs.liqref_engine as engine

    import lr_reduction
    from lr_reduction import binary_processing, nr_tools
    from lr_reduction.direct_beam_maker import Direct_Beam

    return Library(Direct_Beam, binary_processing.get_log_values, nr_tools.read_settings,
                   str(getattr(lr_reduction, "__version__", "unknown")), engine.COMMIT)


def _run_number(run):
    if isinstance(run, bool):
        raise LiqrefError("a run is a whole number above zero, not %r" % (run,))
    try:
        number = operator.index(run)
    except TypeError:
        raise LiqrefError("a run is a whole number above zero, not %r" % (run,)) from None
    if number <= 0:
        raise LiqrefError("a run is a whole number above zero, not %r" % (run,))
    return int(number)


def _asked(runs, raw_directory, name, attenuation_file):
    """The runs as ints and the raw directory, or K2's error for what B2 refuses."""
    if not runs:
        raise LiqrefError("no runs to make a direct beam from")
    numbers = [_run_number(run) for run in runs]
    twice = sorted(set(number for number in numbers if numbers.count(number) > 1))
    if twice:
        raise LiqrefError("a run given twice: %s" % ", ".join(str(number) for number in twice))
    if not raw_directory or not os.path.isdir(raw_directory):
        raise LiqrefError("the raw directory is not a directory: %r" % (raw_directory,))
    raw_directory = os.fspath(raw_directory)
    for number in numbers:
        if not os.path.isfile(os.path.join(raw_directory, "REF_L_%d.nxs.h5" % number)):
            raise LiqrefError("run %d: its file REF_L_%d.nxs.h5 is not in the raw directory" % (number, number))
    if name is not None:
        beams._plain_name(name)
    if attenuation_file is not None and not os.path.isfile(attenuation_file):
        raise LiqrefError("the attenuation file given is not a file: %r" % (attenuation_file,))
    return numbers, raw_directory


def _one_angle(numbers, angles):
    """Refuse runs of more than one angle, or an angle that is not finite (B3)."""
    for number, angle in zip(numbers, angles):
        if not math.isfinite(angle):
            raise LiqrefError("run %d: its detector angle is not a finite number (%r)" % (number, angle))
    if max(angles) - min(angles) - SAME_ANGLE > ANGLE_TOLERANCE:
        raise LiqrefError("the runs are not of one angle (they differ by more than %s degree): %s" % (
            SAME_ANGLE, ", ".join("run %d at %.3f" % pair for pair in zip(numbers, angles))))


def _cadmium(numbers, starts, attenuation_file, settings, scratch):
    """The Attenuation record and the path of the copy the maker is handed (B5)."""
    given = attenuation_file is not None
    if given:
        path = os.fspath(attenuation_file)
    else:
        named = []
        for start in starts:
            try:
                value = settings(time=start)[SETTING]
            except Exception as error:  # noqa: BLE001 -- every library error is K2's one error type (B8)
                raise LiqrefError("%s: %s" % (type(error).__name__, error)) from error
            if value not in named:
                named.append(value)
        if len(named) > 1:
            raise LiqrefError("the runs name more than one cadmium attenuation file: %s" %
                              ", ".join(str(value) for value in named))
        path = named[0]
    try:
        with open(path, "rb") as handle:
            content = handle.read()
    except (OSError, TypeError, ValueError) as error:
        raise LiqrefError("the cadmium attenuation file %s could not be read (%s); a file can be given "
                          "(attenuation_file)" % (path, type(error).__name__)) from error
    copy = os.path.join(scratch, "cadmium-attenuation.dat")
    try:
        with open(copy, "xb") as handle:
            handle.write(content)
    except OSError as error:  # the opening, the writing and the closing of the copy (D-9, v2)
        raise LiqrefError("the copy of the cadmium attenuation file could not be written (%s)" %
                          type(error).__name__) from error
    return Attenuation(path, hashlib.sha1(content).hexdigest(), len(content), given), copy


def _beam(path, name):
    """K5's DirectBeam of the maker's file, with an origin of its own (B6)."""
    if not os.path.isfile(path):
        raise LiqrefError("the maker left no file")
    beam = beams.read_direct_beam(path)
    for key, said in (("db_pixel", "direct pixel"), ("tthd", "detector angle")):
        value = getattr(beam, key)
        if value is None or not math.isfinite(value):
            raise LiqrefError("the maker's file has no %s that is a finite number (%r)" % (said, value))
    origin = beams.Origin(name, None, hashlib.sha1(beam.content).hexdigest(), len(beam.content), None, beam.db_runs)
    return dataclasses.replace(beam, origin=origin)


def _copy(array):
    import numpy

    return numpy.array(array, copy=True)


def make_direct_beam(runs, raw_directory, name=None, attenuation_file=None, flip_attenuators=False):
    """A ``Made`` from ``runs`` of one angle (B2 to B8). Raises LiqrefError."""
    numbers, raw_directory = _asked(runs, raw_directory, name, attenuation_file)
    if name is None:
        name = "DB_%d.txt" % numbers[0] if len(numbers) == 1 else "DB_%d-%d.txt" % (min(numbers), max(numbers))
    with adapter._LOCK:
        library = _library()
        import matplotlib.pyplot as plt

        figures = set(plt.get_fignums())
        scratch = tempfile.mkdtemp(prefix="quicknxs-liqref-maker-")
        printed = io.StringIO()
        try:
            with contextlib.redirect_stdout(printed):
                angles, starts = [], []
                for number in numbers:
                    try:
                        values = library.log_values(os.path.join(raw_directory, "REF_L_%d.nxs.h5" % number))
                        angle, start = float(values["tthd"]), values["start_time"]
                    except Exception as error:  # noqa: BLE001 -- every library error is K2's one error type (B8)
                        raise LiqrefError("%s: %s" % (type(error).__name__, error), run=number) from error
                    angles.append(angle)
                    starts.append(start)
                _one_angle(numbers, angles)
                attenuation, copy = _cadmium(numbers, starts, attenuation_file, library.settings, scratch)
                made_in = os.path.join(scratch, "made")
                try:
                    maker = library.maker(experiment_id=None, NEXUSpath=raw_directory, savepath=made_in)
                    returned = maker.create_db(list(numbers), name, plot=False, mu_file=copy,
                                               flip_atten=bool(flip_attenuators), return_traces=True,
                                               experiment_id=None)
                except Exception as error:  # noqa: BLE001 -- every library error is K2's one error type (B8)
                    raise LiqrefError("%s: %s" % (type(error).__name__, error)) from error
            beam = _beam(os.path.join(made_in, name), name)
            traces = tuple(Trace(int(run), _copy(wavelength), _copy(intensity))
                           for wavelength, intensity, run in returned[3])
            return Made(beam, tuple(numbers), tuple(trace.run for trace in traces), tuple(zip(numbers, angles)),
                        traces, attenuation, bool(flip_attenuators), library.version, library.commit,
                        printed.getvalue())
        finally:
            for number in set(plt.get_fignums()) - figures:
                plt.close(number)
            shutil.rmtree(scratch, ignore_errors=True)


def save_direct_beam(made, directory, name=None):
    """Write ``made``'s direct beam into ``directory``, which must exist, under its name or ``name``; return the file's
    path (B9, v2). The whole file is put under the name, or nothing: the content is written to a file of a made-up
    name in the directory, created exclusively, then linked to the name (``os.link`` refuses a file, a directory or a
    link of that name, also one that points at nothing), and the made-up name is removed when the save ends and when it
    raises; it can stay if the process is ended during a save, or if the system refuses to remove it, and then K2's
    error names it (v3). Writes over nothing; makes no directory. Raises LiqrefError, an error of the system as its
    cause."""
    used = made.beam.origin.name if name is None else name
    beams._plain_name(used)  # K5's rule, also for the beam's own name (D-6)
    directory = os.fspath(directory)
    if not os.path.isdir(directory):
        raise LiqrefError("the directory does not exist: %s (no directory is made)" % directory)
    target = os.path.join(directory, used)
    if os.path.lexists(target):
        raise LiqrefError("a file named %s is already in the directory: nothing is written over" % used)
    made_up = os.path.join(directory, ".quicknxs-saving-%s" % secrets.token_hex(8))
    created, linked, failing = False, False, None
    try:
        try:
            with open(made_up, "xb") as handle:
                created = True
                handle.write(made.beam.content)
        except OSError as error:
            raise LiqrefError("the direct beam could not be written (%s)" % type(error).__name__) from error
        try:
            os.link(made_up, target)
        except FileExistsError as error:
            raise LiqrefError("a file named %s is already in the directory: nothing is written over" % used) \
                from error
        except OSError as error:
            raise LiqrefError("the direct beam could not be put under its name %s (%s)" % (
                used, type(error).__name__)) from error
        linked = True
    except LiqrefError as error:
        failing = error
        raise
    finally:
        # the made-up file removed (B9 step 5, D-9, v3): one gone already is no error; where the system refuses, a
        # failing save raises its own K2 error naming the made-up file that stays, a made save raises K2's error that
        # says so and names it, and after any other error in flight (an interrupt) that error stands
        if created:
            try:
                os.unlink(made_up)
            except FileNotFoundError:
                pass
            except OSError as error:
                left = os.path.basename(made_up)
                if linked:
                    raise LiqrefError("the direct beam is saved under its name %s; the made-up file %s beside it "
                                      "stays (it could not be removed: %s)" % (used, left, type(error).__name__)) \
                        from error
                if failing is not None:
                    raise LiqrefError("%s; the made-up file %s stays (it could not be removed: %s)" % (
                        failing, left, type(error).__name__)) from failing.__cause__
    return target
