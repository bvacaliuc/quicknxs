"""The window's LIQREF failures said (K12, B8): on every reference row, three of R9's four cases made by the leg, each
through the window's model and its own drawing of each run, with K2's reduction as the leg's own call.

For every row of the reference's manifest, the window made and its model given the row's recipe by K7's harness
(``table_truth.window_row``). ``n`` is the row's count of runs, ``k`` is ``number % n + 1``; the made-up run is 1. The
harness's recipes hold the runs twice, in the recipe's runs and in its settings' ``RBnum`` (V15): where the leg writes
a run, 1 or None, it writes it in both places, and shows first that the two are equal.

1. A run the library cannot reduce: shown first, no file stands where the harness names run 1's, and the row holds no
   run 1; the model is given the row's recipe with position ``k``'s run made 1. With more than one run: the leg's own
   call reduces the recipe with position ``k``'s run None; each other position, opened and drawn by the window, has
   points; ``left_out()`` is one entry, of position ``k`` and run 1, with a reason; the result's sentence names
   position ``k``'s run; its curve is the same bytes as the leg's own call's angle, both written by
   ``program_truth.write_block`` (V14); before ``k``, or where the row does not scale, it is the reference's by the
   harness's comparison; ``curve(1)`` has no points and says that run 1 is left out; the model reduced twice. With
   one run: ``curve(1)`` says that the sequence failed on run 1, nothing is left out, the model reduced once.
2. One band: position ``k``'s background made one band of its two smallest numbers and two zeros (its two largest
   where the two smallest reach beyond the peak on both sides), shown first not to reach beyond the peak on both sides
   with K9's reading saying subtraction is on. With more than one run: each other position as in step 1, the reason
   of the position left out starting ``its background is one band, ``, the curves the same bytes as step 1's leg's
   own call; the model reduced once more. With one run: no points, the sentence of no angle left; not reduced.
3. A setting the library does not know: the row's recipe with ``made_up_setting`` 1; each position has points,
   ``dropped()`` names the setting, the result's sentence ends with B4's sentence of it, and its curve is written to
   ``angle-<position>.dat`` for the harness's hashes; the model reduced once more, its recipe still holding it.
4. No dialog asked for and nothing raised in a slot (K7's harness holds both).

A failure names the manifest row, the step and what failed, never an experiment, a sequence or a run.
"""
import copy
import os

from gate import program_truth, table_truth

MADE_UP_RUN = 1
SETTING = "made_up_setting"
SAID_SETTING = "the setting made_up_setting is not a setting of this library and was not given to it"


def failing(number, step, what, why):
    return "manifest row %d, step %d, %s: %s" % (number, step, what, why)


def _with_run(recipe, position, run):
    """A copy of ``recipe`` with ``run`` (1 or None) at ``position`` in its runs and in its settings' RBnum, where they
    hold it."""
    made = copy.deepcopy(recipe)
    made.runs[position - 1] = run
    held = made.settings.get("RBnum")
    if isinstance(held, (list, tuple)):
        held = list(held)
        held[position - 1] = run
        made.settings["RBnum"] = held
    return made


def _same_runs(recipe):
    held = recipe.settings.get("RBnum")
    return held is None or (isinstance(held, (list, tuple)) and list(held) == list(recipe.runs))


def _band(settings, position):
    """The one band for ``position`` (step 2) and the peak; None where the background is not four numbers or the peak
    not two."""
    from quicknxs.liqref import sequence

    background = settings.get("BkgROI")[position - 1] if isinstance(settings.get("BkgROI"), list) and \
        len(settings["BkgROI"]) >= position else None
    lows, highs = settings.get("RB_Ymin"), settings.get("RB_Ymax")
    if not (isinstance(background, (list, tuple)) and len(background) == 4 and
            all(sequence.number(value) for value in background) and isinstance(lows, list) and
            isinstance(highs, list) and len(lows) >= position and len(highs) >= position):
        return None, None
    peak = (lows[position - 1], highs[position - 1])
    ordered = sorted(background)

    def beyond(band):
        return band[0] < peak[0] and band[1] > peak[1]

    return (ordered[:2] if not beyond(ordered[:2]) else ordered[2:]), peak


def _bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def _drawn(gui, path_of, run):
    gui.fileOpen(path_of(run), do_plot=False)
    gui.calc_refl()
    return gui.refl


def walk(gui, number, given, positions, path_of, reduce, compare, scratch):
    """Steps 1 to 3 for one row: ``gui`` the window (its delayed trigger a recorder), its model holding ``given``;
    ``positions`` the (position, run) of the sequence; ``path_of(run)`` a run's file; ``reduce(recipe)`` K2's reduction
    called by the leg; ``compare(position, path)`` whether a curve written at ``path`` is the reference's. Step 3's
    curves are written to ``scratch/angle-<position>.dat``. Returns what failed (nothing: the row holds)."""
    from quicknxs.liqref import bands

    model, problems = gui.liqref, []
    n = len(positions)
    k = number % n + 1
    runs = dict(positions)
    if not _same_runs(given):
        return [failing(number, 1, "the recipe", "its settings' RBnum is not its runs")]
    if MADE_UP_RUN in runs.values() or os.path.exists(path_of(MADE_UP_RUN)):
        return [failing(number, 1, "the made-up run", "the row holds it, or a file stands where it would be read")]
    scales = given.settings.get("AutoScale") is True
    mine = {}
    # step 1: a run the library cannot reduce
    made = _with_run(given, k, MADE_UP_RUN)
    start = model.reductions
    model.set_recipe(made)
    if n > 1:
        try:
            direct = reduce(_with_run(given, k, None))
        except Exception as error:  # noqa: BLE001 -- a failure of the row
            return problems + [failing(number, 1, "the reduction", "the leg's own call failed: %s" %
                                       type(error).__name__)]
        angles = {angle.position: angle for angle in direct.angles}
        for position, run in positions:
            if position == k:
                continue
            result = _drawn(gui, path_of, run)
            what = "position %d" % position
            if not len(result.Q):
                problems.append(failing(number, 1, what, "the window's result has no points"))
                continue
            left = model.left_out()
            if len(left) != 1 or left[0].position != k or left[0].run != MADE_UP_RUN or not left[0].reason:
                problems.append(failing(number, 1, what, "what is left out is not position %d's made-up run" % k))
            if "position %d (run %d): " % (k, MADE_UP_RUN) not in (result.said or ""):
                problems.append(failing(number, 1, what, "the sentence does not name the run left out"))
            window, leg = (os.path.join(scratch, "step1-%s-%d.dat" % (who, position)) for who in ("window", "leg"))
            program_truth.write_block(window, result)
            if position not in angles:
                problems.append(failing(number, 1, what, "the leg's own call gave no curve"))
                continue
            program_truth.write_block(leg, angles[position])
            mine[position] = _bytes(leg)
            if _bytes(window) != mine[position]:
                problems.append(failing(number, 1, what, "the window's curve is not the leg's own call's"))
            if (position < k or not scales) and not compare(position, window):
                problems.append(failing(number, 1, what, "the curve is not the reference's"))
        curve = model.curve(MADE_UP_RUN)
        if len(curve.Q) or not (curve.said or "").startswith(
                "run %d (position %d of %d) is left out of the reduction: " % (MADE_UP_RUN, k, n)):
            problems.append(failing(number, 1, "the made-up run", "it is not said to be left out"))
        if model.reductions - start != 2:
            problems.append(failing(number, 1, "the reduction", "the model reduced %d times, not twice" %
                                    (model.reductions - start)))
    else:
        curve = model.curve(MADE_UP_RUN)
        if len(curve.Q) or not (curve.said or "").startswith(
                "the reduction of the sequence failed: LiqrefError: run %d: " % MADE_UP_RUN) or model.left_out():
            problems.append(failing(number, 1, "the made-up run", "the sequence's failure is not said for it"))
        if model.reductions - start != 1:
            problems.append(failing(number, 1, "the reduction", "the model reduced %d times, not once" %
                                    (model.reductions - start)))
    # step 2: one band
    band, peak = _band(given.settings, k)
    if band is None or (band[0] < peak[0] and band[1] > peak[1]) or bands.read(given.settings, k).subtract is not True:
        problems.append(failing(number, 2, "position %d's background" % k, "no band beside the peak can be made"))
        return problems
    made = copy.deepcopy(given)
    made.settings["BkgROI"][k - 1] = [band[0], band[1], 0, 0]
    start = model.reductions
    model.set_recipe(made)
    if n > 1:
        for position, run in positions:
            if position == k:
                continue
            result = _drawn(gui, path_of, run)
            what = "position %d" % position
            if not len(result.Q):
                problems.append(failing(number, 2, what, "the window's result has no points"))
                continue
            left = model.left_out()
            if len(left) != 1 or left[0].position != k or left[0].run != runs[k] or \
                    not left[0].reason.startswith("its background is one band, "):
                problems.append(failing(number, 2, what, "what is left out is not position %d's band" % k))
            window = os.path.join(scratch, "step2-window-%d.dat" % position)
            program_truth.write_block(window, result)
            if position in mine and _bytes(window) != mine[position]:
                problems.append(failing(number, 2, what, "the window's curve is not step 1's own call's"))
        if model.reductions - start != 1:
            problems.append(failing(number, 2, "the reduction", "the model reduced %d times, not once" %
                                    (model.reductions - start)))
    else:
        result = _drawn(gui, path_of, runs[k])
        if len(result.Q) or not (result.said or "").startswith(
                "the reduction of the sequence failed: LiqrefError: no angle is left to reduce; left out before it: "
                "position 1 (run "):
            problems.append(failing(number, 2, "position 1", "the sentence of no angle left is not said"))
        if model.reductions != start:
            problems.append(failing(number, 2, "the reduction", "the model reduced"))
    # step 3: a setting the library does not know
    made = copy.deepcopy(given)
    made.settings[SETTING] = 1
    start = model.reductions
    model.set_recipe(made)
    for position, run in positions:
        result = _drawn(gui, path_of, run)
        what = "position %d" % position
        if not len(result.Q):
            problems.append(failing(number, 3, what, "the window's result has no points"))
            continue
        if model.dropped() != (SETTING,):
            problems.append(failing(number, 3, what, "the setting is not said to be dropped"))
        if not (result.said or "").endswith(SAID_SETTING):
            problems.append(failing(number, 3, what, "the sentence does not end with the setting's"))
        path = os.path.join(scratch, "angle-%d.dat" % position)
        program_truth.write_block(path, result)
    if model.reductions - start != 1:
        problems.append(failing(number, 3, "the reduction", "the model reduced %d times, not once" %
                                (model.reductions - start)))
    if model.recipe.settings.get(SETTING) != 1:
        problems.append(failing(number, 3, "the recipe", "it no longer holds the setting"))
    return problems


def failures_row(row):
    """One manifest row through the window's failures, made by K7's harness (``table_truth.window_row``) and walked by
    K12's walk with K2's reduction as the leg's own call; (outcome, detail). A function of this module, so that K1's
    rows machinery can send it to its workers."""
    from quicknxs.liqref.adapter import reduce_recipe

    return table_truth.window_row(row, lambda gui, number, given, positions, path_of, compare, scratch: walk(
        gui, number, given, positions, path_of, reduce_recipe, compare, scratch), "failures-row-%02d")
