"""The panel of a LIQREF sequence's own settings (K8, B6): a form of nine widgets, one for each member of
``quicknxs/liqref/settings.py``, and a label of the factors the library used (B8). It does not import the model and
holds no setting of its own: the window fills it with ``fill`` and answers its one signal, ``asked(member, value)``.

A combo box's ``activated`` gives its entry's text, a checkbox's ``clicked`` its truth value, a line edit's
``editingFinished`` its text where it was typed (``isModified()``), which it makes false first: a change the program
makes gives nothing. A fill does not touch a line edit being typed. A member that is not taken (None) is shown empty
and disabled, with the tooltip K7's table gives such a cell; with nothing to fill, the panel is blank.
"""
from qtpy import QtCore, QtWidgets

from quicknxs.liqref import settings

NOT_TAKEN = u"Not shown: the sequence's settings hold no value the window takes here."
FACTORS_TIP = u"The scale factor the library used for each angle at the last reduction."
LABELS = (("angles", u"Calculated angles"), ("normalize", u"Normalize the first angle"), ("limit", u"at and below Q"),
          ("autoscale", u"Scale each angle to the one before"), ("factors", u"Factors used"), ("qbin", u"Q bin"),
          ("resolution", u"Detector resolution"), ("width", u"Width"), ("wavelength", u"Wavelength limits"),
          ("timebin", u"Time bin"))
COMBOS, CHECKS = ("angles", "resolution"), ("normalize", "autoscale")


def factors_text(factors):
    """B8: the factors the library used, each with four significant digits, ``?`` for one not known."""
    if factors is None:
        return u""
    return u", ".join(u"?" if factor is None else u"%.4g" % factor for factor in factors)


class SettingsPanel(QtWidgets.QWidget):
    """The nine widgets of a LIQREF sequence's own settings, and the factors the library used (K8, B6, B8)."""

    asked = QtCore.Signal(str, object)

    def __init__(self, parent=None):
        QtWidgets.QWidget.__init__(self, parent)
        form = QtWidgets.QFormLayout(self)
        self.state = QtWidgets.QLabel(self)
        form.addRow(self.state)
        self.labels = {}
        for member, label in LABELS:
            if member in COMBOS:
                widget = QtWidgets.QComboBox(self)  # its entries at the first fill (K12, B7)
                widget.activated.connect(lambda index, member=member, widget=widget:
                                         self.asked.emit(member, widget.itemText(index)))
            elif member in CHECKS:
                widget = QtWidgets.QCheckBox(self)
                widget.clicked.connect(lambda checked, member=member: self.asked.emit(member, bool(checked)))
            elif member == "factors":
                widget = QtWidgets.QLabel(self)
                widget.setToolTip(FACTORS_TIP)
            else:
                widget = QtWidgets.QLineEdit(self)
                widget.editingFinished.connect(lambda member=member, widget=widget: self._finished(member, widget))
            setattr(self, member, widget)
            self.labels[member] = QtWidgets.QLabel(label, self)
            form.addRow(self.labels[member], widget)
        self.wavelength.setPlaceholderText(u"left to the library")
        self.fill(None, None, 0)

    def _finished(self, member, widget):
        if widget.isModified():
            widget.setModified(False)
            self.asked.emit(member, widget.text())

    def _blank(self, member, tip=u""):
        widget = getattr(self, member)
        if member in COMBOS:
            widget.setCurrentIndex(-1)
        elif member in CHECKS:
            widget.setChecked(False)
        else:
            widget.setText(u"")  # not clear(): Qt counts clear() as an edit, and the field would read as typed
        widget.setEnabled(False)
        widget.setToolTip(tip)

    def fill(self, read, factors, angles):
        """The panel filled from a ``Settings`` (``read``), the factors the library used and the count of angles; with
        None for ``read``, blank."""
        if read is None:
            self.state.setText(u"No LIQREF sequence is shown.")
            for member in settings.MEMBERS:
                self._blank(member)
            self.factors.setText(u"")
            return
        self.state.setText(u"LIQREF sequence of %d %s." % (angles, u"angle" if angles == 1 else u"angles"))
        for member in COMBOS:
            widget = getattr(self, member)
            if not widget.count():  # the library's lists, read at the first fill and not when the panel is made (D-9)
                widget.addItems(list(settings.choices(member)))
        for member in settings.MEMBERS:
            value = getattr(read, member)
            widget = getattr(self, member)
            if value is None:
                self._blank(member, NOT_TAKEN)
                continue
            widget.setEnabled(True)
            widget.setToolTip(u"")
            if member in COMBOS:
                widget.setCurrentIndex(widget.findText(value))
            elif member in CHECKS:
                widget.setChecked(value)
            elif not widget.isModified():
                widget.setText(settings.text(member, value))
        self.factors.setText(factors_text(factors))
