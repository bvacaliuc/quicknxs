"""The window's panel of a LIQREF sequence's settings (K8, B9): each widget holds what the row's recipe holds, read by
the leg itself; each setting changed through its widget reaches the model as the leg writes it and gives through the
window what K2's reduction of that recipe gives; put back, the reduction through the window is the reference's.

For every row of the reference's manifest, the window made and its model given the row's recipe by K7's leg's own
function (``table_truth.window_row``), its delayed trigger answered by a recorder:

1. The first position's run opened: each of the nine widgets holds the leg's own reading of the recipe (read here, not
   through ``quicknxs/liqref/settings.py``; a number's text by ``table_truth.text``), and ``state`` the runs' count. A
   setting the window does not take fails, and says which.
2. Each setting changed through its widget: ``angles`` to ``detector_angle`` where it shows ``off``, else to ``off``;
   ``autoscale`` clicked; ``normalize`` clicked, the model then holding ``Normalize`` as the other truth value, and
   clicked again (amended at the build: no normalized sequence is reduced); ``limit``, ``qbin``, ``width`` and
   ``timebin`` typed with the text of twice the number each holds; ``resolution`` to its other entry; ``wavelength``,
   only where it shows one pair whose second number is more than 1 above its first, typed ``<min + 0.25> to
   <max - 0.25>``. The model's recipe is then the leg's own changed copy of the row's (types included).
3. With the first run looked at, ``calc_refl()``; then for each position ``fileOpen``, ``calc_refl()``: the window's
   result, written as K7's leg writes a curve, is the same bytes as that position's angle of K2's ``reduce_recipe``
   called by the leg on its changed copy; ``factors`` shows that call's factors; the model reduced once.
4. Each setting put back through its widget: the recipe is the one given (types included); then for each position
   ``fileOpen``, ``calc_refl()``, the curve written to ``angle-<position>.dat`` for the reference's hashes; the model
   reduced twice in all.
5. No dialog asked for and nothing raised in a slot (K7's harness holds them); no reduction failed.

A failure names the manifest row, the step and the member, never an experiment, a sequence or a run.
"""
import copy
import os

from gate import program_truth, table_truth

NINE = ("angles", "normalize", "limit", "autoscale", "qbin", "resolution", "width", "wavelength", "timebin")
NUMBERS = {"limit": "Qnorm", "qbin": "dqbin", "width": "DetSigma", "timebin": "tof_bin"}


def failing(number, step, member, what):
    return "manifest row %d, step %d, %s: %s" % (number, step, member, what)


def _defaults():
    import quicknxs.liqref_engine  # noqa: F401 -- the library's copy, as `lr_reduction`
    from lr_reduction.nr_reduction_config import NRReductionConfig

    return vars(NRReductionConfig())


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value == value and \
        abs(value) != float("inf")


def reading(recipe):
    """The leg's own reading of the recipe: each member's value (the library's default where the settings do not hold
    it), or None where it is no value the window takes."""
    settings, held, count = recipe.settings, _defaults(), len(recipe.runs)

    def value(name):
        return settings[name] if name in settings else held[name]

    found = {}
    angles = value("useCalcTheta")
    if angles is False or angles is None:
        found["angles"] = "off"
    elif angles is True:
        found["angles"] = "detector_angle"
    else:
        found["angles"] = angles.lower() if isinstance(angles, str) and angles.lower() in ("detector_angle",
                                                                                           "sample_angle") else None
    for member, name in (("normalize", "Normalize"), ("autoscale", "AutoScale")):
        found[member] = value(name) if isinstance(value(name), bool) else None
    for member, name in NUMBERS.items():
        found[member] = value(name) if _number(value(name)) and value(name) > 0 else None
    if found["qbin"] is not None and not (_number(value("qmin")) and _number(value("qmax")) and
                                          0 < value("qmin") < value("qmax")):
        found["qbin"] = None
    found["resolution"] = value("DetResFn") if value("DetResFn") in ("rectangular", "gaussian") else None
    lows, highs = settings.get("LambdaMin"), settings.get("LambdaMax")
    if lows in (None, []) and highs in (None, []):
        found["wavelength"] = "library"
    elif isinstance(lows, list) and isinstance(highs, list) and len(lows) >= count and len(highs) >= count and count:
        pairs = [(lows[i], highs[i]) for i in range(count)]
        if all(_number(low) and _number(high) and 0 < low < high for low, high in pairs):
            found["wavelength"] = pairs[0] if all(pair == pairs[0] for pair in pairs) else "by angle"
        else:
            found["wavelength"] = None
    else:
        found["wavelength"] = None
    return found


def shown(member, value):
    """What the member's widget shows for ``value``, as the leg writes it."""
    if member in ("normalize", "autoscale", "angles", "resolution"):
        return value
    if value == "library":
        return ""
    if value == "by angle":
        return "by angle"
    if isinstance(value, tuple):
        return "%s to %s" % tuple(table_truth.text(number) for number in value)
    return table_truth.text(value)


def _widget(panel, member):
    widget = getattr(panel, member)
    if member in ("angles", "resolution"):
        return widget.currentText() if widget.currentIndex() >= 0 else None
    if member in ("normalize", "autoscale"):
        return widget.isChecked()
    return widget.text()


def _type(widget, text):
    widget.setText(text)
    widget.setModified(True)
    widget.editingFinished.emit()


def _choose(widget, entry):
    widget.setCurrentIndex(widget.findText(entry))
    widget.activated.emit(widget.currentIndex())


def _changed(given, read):
    """The leg's own changed copy of the recipe (step 2), and the widgets' gestures that make it."""
    changed, count = copy.deepcopy(given), len(given.runs)
    settings, gestures = changed.settings, []
    angles = "detector_angle" if read["angles"] == "off" else "off"
    settings["useCalcTheta"] = False if angles == "off" else angles
    gestures.append(("angles", "choose", angles))
    settings["AutoScale"] = not read["autoscale"]
    gestures.append(("autoscale", "click", None))
    gestures.append(("normalize", "click twice", None))
    for member, name in NUMBERS.items():
        settings[name] = read[member] * 2
        gestures.append((member, "type", table_truth.text(read[member] * 2)))
    resolution = "gaussian" if read["resolution"] == "rectangular" else "rectangular"
    settings["DetResFn"] = resolution
    gestures.append(("resolution", "choose", resolution))
    pair = read["wavelength"]
    if isinstance(pair, tuple) and pair[1] - pair[0] > 1:
        low, high = pair[0] + 0.25, pair[1] - 0.25
        for name, number in (("LambdaMin", low), ("LambdaMax", high)):
            settings[name][:count] = [number] * count
        gestures.append(("wavelength", "type", "%s to %s" % (table_truth.text(low), table_truth.text(high))))
    return changed, gestures


def _gesture(gui, member, kind, value, normalize=None, problems=None, number=None):
    panel = gui.liqrefSettings
    widget = getattr(panel, member)
    if kind == "choose":
        _choose(widget, value)
    elif kind == "type":
        _type(widget, value)
    elif kind == "click":
        widget.click()
    else:  # the normalization: on and off again, the model held to it both ways
        widget.click()
        if gui.liqref.recipe.settings.get("Normalize") is not (not normalize):
            problems.append(failing(number, 2, member, "clicked, the model does not hold the other truth value"))
        widget.click()


def walk(gui, number, given, positions, path_of, reduce, compare, scratch):
    """Steps 1 to 4 for one row: ``gui`` the window (its delayed trigger a recorder), its model holding ``given``;
    ``positions`` the (position, run) of the sequence; ``path_of(run)`` a run's file; ``reduce(recipe)`` K2's reduction
    called by the leg; ``compare(position, path)`` whether a curve written at ``path`` is the reference's. Step 4's
    curves are written to ``scratch/angle-<position>.dat``. Returns what failed (nothing: the row holds)."""
    from quicknxs.liqref.model import LiqrefReflectivity, _same

    model, panel, problems = gui.liqref, gui.liqrefSettings, []
    gui.fileOpen(path_of(positions[0][1]), do_plot=False)
    read = reading(given)
    if panel.state.text() != "LIQREF sequence of %d %s." % (len(positions), "angle" if len(positions) == 1 else
                                                           "angles"):
        problems.append(failing(number, 1, "state", "the panel does not hold the runs' count"))
    for member in NINE:
        if read[member] is None:
            problems.append(failing(number, 1, member, "the window does not take it"))
        elif _widget(panel, member) != shown(member, read[member]):
            problems.append(failing(number, 1, member, "the widget does not hold the recipe's value"))
    if problems:
        return problems
    changed, gestures = _changed(given, read)
    for member, kind, value in gestures:
        _gesture(gui, member, kind, value, read["normalize"], problems, number)
    if not _same(model.recipe, changed):
        problems.append(failing(number, 2, "the recipe", "it is not the leg's own changed copy"))
    try:
        direct = reduce(copy.deepcopy(changed))
    except Exception as error:  # noqa: BLE001 -- a failure of the row
        return problems + [failing(number, 3, "the reduction", "the leg's own call failed: %s" % type(error).__name__)]
    angles = {angle.position: angle for angle in direct.angles}
    gui.fileOpen(path_of(positions[0][1]), do_plot=False)
    gui.calc_refl()
    for position, run in positions:
        gui.fileOpen(path_of(run), do_plot=False)
        gui.calc_refl()
        mine, theirs = (os.path.join(scratch, "changed-%s-%d.dat" % (who, position)) for who in ("window", "leg"))
        why = table_truth._write(gui, mine)
        if why is not None or position not in angles:
            problems.append(failing(number, 3, "position %d" % position, why or "the leg's call gave no curve"))
            continue
        program_truth.write_block(theirs, angles[position])
        with open(mine, "rb") as one, open(theirs, "rb") as other:
            if one.read() != other.read():
                problems.append(failing(number, 3, "position %d" % position, "the window's curve is not the one K2's "
                                                                            "reduction gives"))
    factors = direct.settings.get("ScaleFactor") if isinstance(getattr(direct, "settings", None), dict) else None
    expected = ", ".join("%.4g" % factors[i] if isinstance(factors, list) and len(factors) > i and
                         _number(factors[i]) else "?" for i in range(len(positions)))
    if panel.factors.text() != expected:
        problems.append(failing(number, 3, "factors", "the panel does not show the factors the library used"))
    if model.reductions != 1:
        problems.append(failing(number, 3, "the reduction", "the changed recipe was reduced %d times, not once" %
                                model.reductions))
    for member, kind, value in gestures:
        if kind == "choose":
            _choose(getattr(panel, member), read[member])
        elif kind == "click":
            getattr(panel, member).click()
        elif kind == "type":
            _type(getattr(panel, member), shown(member, read[member]))
    if not _same(model.recipe, given):
        problems.append(failing(number, 4, "the recipe", "put back, it is not the one given"))
    for position, run in positions:
        gui.fileOpen(path_of(run), do_plot=False)
        gui.calc_refl()
        path = os.path.join(scratch, "angle-%d.dat" % position)
        why = table_truth._write(gui, path)
        if why is not None:
            problems.append(failing(number, 4, "position %d" % position, why))
        elif not compare(position, path):
            problems.append(failing(number, 4, "position %d" % position, "the curve is not the reference's"))
    if model.reductions != 2:
        problems.append(failing(number, 4, "the reduction", "the sequence was reduced %d times, not twice" %
                                model.reductions))
    if not isinstance(gui.refl, LiqrefReflectivity):
        problems.append(failing(number, 4, "the result", "the window's result is not a LIQREF result"))
    return problems


def settings_row(row):
    """One manifest row through the window's settings panel, made by K7's harness (``table_truth.window_row``) and
    walked by K8's walk with K2's reduction as the leg's own call; (outcome, detail). A function of this module, so that
    K1's rows machinery can send it to its workers."""
    from quicknxs.liqref.adapter import reduce_recipe

    return table_truth.window_row(row, lambda gui, number, given, positions, path_of, compare, scratch: walk(
        gui, number, given, positions, path_of, reduce_recipe, compare, scratch), "settings-row-%02d")
