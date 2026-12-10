#-*- coding: utf-8 -*-
'''
Module including main GUI class with all signal handling and plot creation.
'''

import os
import signal
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from glob import glob
from time import time
from numpy import where, pi, newaxis, log10, savetxt, array
from matplotlib.lines import Line2D
from qtpy import QtWidgets, QtGui, QtCore
try:
  from qtpy import QtWebKit
except ImportError:
  QtWebKit=None

#from logging import info, debug
from . import results
from .liqref import bands as liqref_bands
from .liqref.adapter import LiqrefError
from .liqref.model import NOT_AVAILABLE, LiqrefReflectivity, Model as LiqrefModel
from .liqref import sequence as liqref_sequence
from .liqref import settings as liqref_settings
from .liqref.settings_panel import SettingsPanel as LiqrefSettingsPanel
from .activity_status import ActivityIndicator
from .advanced_background import BackgroundDialog
from .compare_plots import CompareDialog
from .config import paths, instrument, gui, export, misc
from .decorators import log_call, log_input, log_both
from .default_interface import Ui_MainWindow
from .gui_logging import install_gui_handler, excepthook_overwrite
from .gui_utils import DelayedTrigger, ReduceDialog, Reducer
from .nxs_gui import NXSDialog
from .quicklog_gui import QuicklogWindow
from .point_picker import PointPicker
from .polarization_gui import PolarizationDialog
from .qcalc import get_total_reflection, get_scaling, get_xpos, get_yregion, get_xregion
from .qio import HeaderParser, HeaderCreator
from .qreduce import NXSData, NXSMultiData, OffSpecular, time_from_header, \
                     GISANS, XMLData, locate_file, MANTID_OFFSPEC_FLUX_FLOOR
from .rawcompare_plots import RawCompare
from .separate_plots import ReductionPreviewDialog
from .database_dialog import DatabaseDialog
from .version import str_version
from logging import info, warning, error, debug


def _format_log_value(value):
  '''Render a DASlog value robustly for display.

  ``%g`` raises ``TypeError`` on numpy arrays with ndim > 0 (the (1, 1)
  string-typed DASlogs in modern ``.nxs.h5`` files trigger this).  Try a
  numeric format first, then fall back to ``str()`` for bytes / strings /
  anything else.
  '''
  try:
    return u'%g'%value
  except (TypeError, ValueError):
    if isinstance(value, bytes):
      try:
        return value.decode('utf-8')
      except UnicodeDecodeError:
        return repr(value)
    return str(value)


@dataclass
class ExtractionRegion:
  '''Spatial extraction region for one GUI *role* (direct-beam or
  reflectivity).

  The GUI shares a single set of region spinboxes between two distinct
  roles: capturing a direct beam (wide beam profile) and extracting a
  reflectivity (narrow sample stripe).  Keeping the region for each role
  in its own ``ExtractionRegion`` lets the spinboxes mirror whichever
  role the active file belongs to, so one role can no longer scrape the
  other's stale widths (see ``plan/prompt-30-decouple-db-refl-ui.md``).

  Fields use the same units/keys as ``Reflectivity.options`` (``scale``
  is linear; the ``refScale`` spinbox shows ``log10(scale)``).
  '''
  x_pos: float = 206.0
  x_width: float = 9.0
  y_pos: float = 120.0
  y_width: float = 120.0
  bg_pos: float = 80.0
  bg_width: float = 40.0
  scale: float = 1.0

  @classmethod
  def from_options(cls, opts):
    '''Build a region from a ``Reflectivity.options`` dict.'''
    base=cls()
    return cls(
      x_pos=opts.get('x_pos', base.x_pos),
      x_width=opts.get('x_width', base.x_width),
      y_pos=opts.get('y_pos', base.y_pos),
      y_width=opts.get('y_width', base.y_width),
      bg_pos=opts.get('bg_pos', base.bg_pos),
      bg_width=opts.get('bg_width', base.bg_width),
      scale=opts.get('scale', base.scale),
      )


class gisansCalcThread(QtCore.QThread):
  '''
  Perform GISANS scattering calculations in the background.
  '''
  updateProgress=QtCore.Signal(float)
  gisans=None

  def __init__(self, dataset, options):
    QtCore.QThread.__init__(self)
    self.dataset=dataset
    self.options=options

  def run(self):
    gisans=[]
    for i, dataset in enumerate(self.dataset):
      gisans.append(GISANS(dataset, **self.options))
      self.updateProgress.emit(float(i+1)/len(self.dataset))
    self.gisans=gisans



# K7, B6: the reduction table's fifteen columns for a LIQREF sequence: the header, the member of an angle (None: the
# position), and the index within a pair or an entry
SEQUENCE_COLUMNS=((u'Pos', None, None), (u'Run', 'run', None), (u'Direct beam', 'beam', None),
                  (u'Peak lo', 'peak', 0), (u'Peak hi', 'peak', 1), (u'Bg 1', 'background', 0),
                  (u'Bg 2', 'background', 1), (u'Bg 3', 'background', 2), (u'Bg 4', 'background', 3),
                  (u'Subtract', 'subtract', None), (u'TOF min', 'tof', 0), (u'TOF max', 'tof', 1),
                  (u'Method', 'method', None), (u'Offset', 'shift', None), (u'Scale', 'scale', None))
SEQUENCE_WORDS={'run': u'run', 'beam': u'direct beam', 'peak': u'peak', 'background': u'background',
                'subtract': u'background subtraction', 'tof': u'time-of-flight range', 'method': u'method',
                'shift': u'angle offset', 'scale': u'scale factor'}

class MainGUI(QtWidgets.QMainWindow):
  '''
  The program top level window with all direct event handling.
  '''
  active_folder=instrument.data_base
  active_file=u''
  last_mtime=0. #: Stores the last time the current file has been modified
  _active_data=None
  ref_list_channels=[] #: Store which channels are available for stored reflectivities
  _refl=None #: Reflectivity of the active dataset
  ref_norm={} #: Store normalization data with extraction information
  cut_areas={'fan': (0, 0)} #: store cut points options for each normalization file used
  auto_change_active=False
  reduction_list=[] #: Store information and data of reflectivities from different files
  color=None
  open_plots=[] #: to keep non modal dialogs open when their caller is destroyed
  channels=[] #: Available channels of the active dataset
  active_channel='x' #: Selected channel for the overview and projection plots
  _control_down=False
  # Auto-fit Imin/Imax to the actual data extent on the FIRST off-spec
  # preview after a clear-or-add-from-empty event; subsequent user edits
  # of offspecImin / offspecImax win and disable auto-fit until the
  # reduction list is cleared again.  See plan/prompt-35-todo.md N5.
  _offspec_auto_fit_pending=True
  y_bg=0.
  background_dialog=None
  # threads
  _gisansThread=None
  _pending_header=None
  _last_event_update=0.0
  # keep the direct beam selection for one file here
  _norm_selected=None
  # plot line storages
  _x_projection=None
  _y_projection=None
  _picked_line=None
  proj_lines=None
  overview_lines=None
  # colors for the reflecitivy lines
  _refl_color_list=['blue', 'red', 'green', 'purple', '#aaaa00', 'cyan']
  _extension_scripts=None

  ##### for IPython mode, keep namespace up to date ######
  @property
  def active_data(self): return self._active_data
  @active_data.setter
  def active_data(self, value):
    if self.ipython:
      self.ipython.namespace['data']=value
    self._active_data=value
  @property
  def refl(self): return self._refl
  @refl.setter
  def refl(self, value):
    if self.ipython:
      self.ipython.namespace['refl']=value
    self._refl=value
  ##### for IPython mode, keep namespace up to date ######

  fileLoaded=QtCore.Signal()
  initiateProjectionPlot=QtCore.Signal(bool)
  initiateReflectivityPlot=QtCore.Signal(bool)
  reflectivityUpdated=QtCore.Signal(bool)

  def __init__(self, argv=[], parent=None):
    if parent is None:
      QtWidgets.QMainWindow.__init__(self)
    else:
      QtWidgets.QMainWindow.__init__(self, parent, QtCore.Qt.Window)

    self.auto_change_active=True
    if gui.interface!='default':
      exec('from .%s_interface import Ui_MainWindow'%gui.interface)
    self.ui=Ui_MainWindow()
    self.ui.setupUi(self)
    install_gui_handler(self)
    # the LIQREF sequence the window shows; results.reflectivity answers a LIQREF dataset from it
    self.liqref=LiqrefModel()
    results.use(self.liqref)
    self._liqref_sentence=None # the last LIQREF sentence said inside a busy scope (_say_liqref)
    # K9: the form's own texts (B2), and what the window keeps for a LIQREF sequence's bands (B6 to B8): the run shown
    # in sequence mode (None: window mode), the window's own values kept on entering it, the bands shown (the model's,
    # or during a drag what the mouse holds), what a drag holds, and the two lines more that sequence mode draws
    ui=self.ui
    self._form_own=((ui.label_4.text(), ui.label_4.toolTip()), (ui.label_3.text(), ui.label_3.toolTip()),
                    ui.bgActive.text())
    self._form_tips=(ui.bgCenter.toolTip(), ui.bgWidth.toolTip())
    self._band_run=None
    self._own_band_values=None
    self._shown_bands=None
    self._band_drag=None
    self._band_extra={}
    # K7: the reduction table shows a LIQREF sequence (B5): whether it does, MAGREF's items kept meanwhile, the form's
    # tooltip of "Clear List", and the two actions that move an angle, after "Remove" in each of its widgets
    self._table_sequence=False
    self._table_kept=None
    self._clear_tip=ui.actionClear.toolTip()
    self.actionMoveAngleUp=QtWidgets.QAction(u'Move Angle Up', self)
    self.actionMoveAngleDown=QtWidgets.QAction(u'Move Angle Down', self)
    for widget in ui.actionRemove.associatedWidgets():
      actions=widget.actions()
      if ui.actionRemove in actions:
        after=actions.index(ui.actionRemove)+1
        before=actions[after] if after<len(actions) else None
        for action in (self.actionMoveAngleUp, self.actionMoveAngleDown):
          if before is None:
            widget.addAction(action)
          else:
            widget.insertAction(before, action)
    for action, step in ((self.actionMoveAngleUp, -1), (self.actionMoveAngleDown, 1)):
      action.setVisible(False)
      action.triggered.connect(lambda checked=False, step=step: self._move_angle(step))
    # K8: a LIQREF sequence's own settings in a panel of a dock, hidden, its entry the last of the "Reduction" menu;
    # made before readSettings, so that the window's saved state carries it (B5)
    self.liqrefSettings=LiqrefSettingsPanel(self)
    self.liqrefSettingsDock=QtWidgets.QDockWidget(u'LIQREF sequence settings', self)
    self.liqrefSettingsDock.setObjectName('liqrefSettingsDock')
    self.liqrefSettingsDock.setWidget(self.liqrefSettings)
    self.addDockWidget(QtCore.Qt.RightDockWidgetArea, self.liqrefSettingsDock)
    self.liqrefSettingsDock.hide()
    ui.menuReduction.addAction(self.liqrefSettingsDock.toggleViewAction())
    self._settings_blank=True
    self.liqrefSettings.asked.connect(self._sequence_setting_asked)
    self.setWindowTitle(u'QuickNXS   %s'%str_version)
    self._updateInstrumentLabels()

    # Immediate-feedback status channel: shows what an action is doing the
    # instant it starts (paired with a wait cursor + processEvents below) and a
    # fading "Complete" when the GUI returns to idle.  Added first so it owns
    # the left region of the status bar.
    self._busy_depth=0
    self._cursor_active=False
    self.activity_indicator=ActivityIndicator(self.ui.statusbar)

    # widgets in the statusbar
    self.x_position_indicator=QtWidgets.QLabel(u" x=%g"%0.)
    self.x_position_indicator.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
    self.x_position_indicator.setMaximumWidth(100)
    self.x_position_indicator.setMinimumWidth(100)
    self.ui.statusbar.addPermanentWidget(self.x_position_indicator)
    self.y_position_indicator=QtWidgets.QLabel(u" y=%g"%0.)
    self.y_position_indicator.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
    self.y_position_indicator.setMaximumWidth(100)
    self.y_position_indicator.setMinimumWidth(100)
    self.ui.statusbar.addPermanentWidget(self.y_position_indicator)

    self.cache_indicator=QtWidgets.QLabel("Cache Size: 0.0MB")
    self.ui.statusbar.addPermanentWidget(self.cache_indicator)
    button=QtWidgets.QPushButton('Empty Cache')
    self.ui.statusbar.addPermanentWidget(button)
    button.pressed.connect(self.empty_cache)
    button.setFlat(True)
    button.setMaximumSize(150, 20)

    # hide radio buttons
    for i in range(1, 12):
      getattr(self.ui, 'selectedChannel%i'%i).hide()

    # Off-spec flux-floor control, placed in the Off-Specular tab (the
    # Reflectivity Extraction (Basic) QToolBox page is sized for its original 6
    # rows; adding a row there sprouted scrollbars regardless of how we
    # manipulated the geometry -- see prompt-35-todo.md N1).  BG-X
    # (subtract_background) is driven by the existing `bgActive` checkbox --
    # ONE logical flag, ONE visible control (no redundant mirror).  The flux
    # floor masks off-spec TOF bins where the direct-beam flux is below 10^x
    # of its peak -- the artifact-suppressing replacement for the old λ
    # band-crop.  Spinbox uses valueChanged (v1's immediate-recalc convention);
    # see CLAUDE.md for the deferred v2-Enter harmonization.
    self._offspecFluxFloor=QtWidgets.QDoubleSpinBox(self.ui.OffSpec_Tab)
    self._offspecFluxFloor.setDecimals(1)
    self._offspecFluxFloor.setRange(-8.0, 0.0)
    self._offspecFluxFloor.setSingleStep(0.5)
    self._offspecFluxFloor.setValue(log10(MANTID_OFFSPEC_FLUX_FLOOR))
    self._offspecFluxFloor.setMaximumWidth(60)
    self._offspecFluxFloor.setToolTip(u'Off-spec direct-beam flux floor 10^x: mask TOF bins '
                                      u'where the direct-beam flux is below 10^x of its peak '
                                      u'(removes the 1/flux blow-up at the unilluminated band '
                                      u'edges, e.g. run 44159).')
    _fflabel=QtWidgets.QLabel(u'Flux 10^', self.ui.OffSpec_Tab)
    _fflabel.setToolTip(u'Off-spec direct-beam flux floor (off-spec only).')
    _fflabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
    _offspec_row=QtWidgets.QHBoxLayout()
    _offspec_row.addStretch(1)
    _offspec_row.addWidget(_fflabel)
    _offspec_row.addWidget(self._offspecFluxFloor)
    _offspec_grid=self.ui.OffSpec_Tab.layout()
    if _offspec_grid is not None and hasattr(_offspec_grid, 'addLayout'):
      _offspec_grid.addLayout(_offspec_row, _offspec_grid.rowCount(), 0, 1, 2)
    # Re-render the off-spec preview when bgActive toggles (cheap signal:
    # a toggle is a single discrete event, not a stream) and when the
    # flux-floor spinbox value settles.  Direct-connecting the spinbox
    # would queue a ~30 s replot for every step the user clicks; instead
    # debounce via a 300 ms single-shot QTimer that the spinbox restarts
    # on every value change -- only the last value in a burst fires the
    # actual replot.  See plan/prompt-35-todo.md N4.
    self._offspec_replot_timer=QtCore.QTimer(self)
    self._offspec_replot_timer.setSingleShot(True)
    self._offspec_replot_timer.setInterval(300)
    self._offspec_replot_timer.timeout.connect(self._replotOffspec)
    self._offspecFluxFloor.valueChanged.connect(self._offspec_replot_timer.start)
    self.ui.bgActive.toggled.connect(self._replotOffspec)
    # Detect user edits of the offspec intensity bounds so an auto-fit
    # pass does not overwrite them on the next preview.  The 'changed'
    # signal is also emitted by programmatic setValue, which is why we
    # also gate on `auto_change_active` inside the slot.
    self.ui.offspecImin.valueChanged.connect(self._on_offspec_intensity_user_set)
    self.ui.offspecImax.valueChanged.connect(self._on_offspec_intensity_user_set)

    # create progress bar in statusbar
    self.eventProgress=QtWidgets.QProgressBar(self.ui.statusbar)
    self.eventProgress.setMinimumSize(20, 14)
    self.eventProgress.setMaximumSize(140, 100)
    self.ui.statusbar.addPermanentWidget(self.eventProgress)

    # create menu entries for scripts, if they exist
    if os.path.exists(instrument.EXTENSION_SCRIPTS):
      scripts=[]
      for pyfile in glob(instrument.EXTENSION_SCRIPTS+u'/*.py'):
        sinfo=self.get_script_info(pyfile)
        if sinfo:
          scripts.append(sinfo)
      if len(scripts)>0:
        scripts.sort()
        self._extension_scripts={}

        self.ui.menuTools.addSeparator()
        smenu=self.ui.menuTools.addMenu(u'Extension Scripts')
        for name, info, code in scripts:
          self._extension_scripts[name]=code
          mitem=smenu.addAction(name)
          mitem.triggered.connect(self.run_script)

    self.toggleHide()
    self.readSettings()
    self.ui.plotTab.setCurrentIndex(0)
    # start a separate thread for delayed actions
    self.trigger=DelayedTrigger()
    self.trigger.activate.connect(self.processDelayedTrigger)
    self.trigger.start()
    self.ui.bgCenter.setValue((instrument.START_BG[0]+instrument.START_BG[1])/2.)
    self.ui.bgWidth.setValue((instrument.START_BG[1]-instrument.START_BG[0]))

    self._path_watcher=QtCore.QFileSystemWatcher([self.active_folder], self)
    self._path_watcher.directoryChanged.connect(self.folderModified)
    self.connect_plot_events()
    # watch folder for changes
    self.auto_change_active=False

    # Per-role extraction regions (prompt-30).  The spinboxes mirror
    # whichever region matches the active file's role; capturing a direct
    # beam vs. extracting a reflectivity can no longer scrape each other's
    # stale widths.
    self.region_db=self._read_region_from_ui()
    self.region_refl=self._read_region_from_ui()
    self.active_role='refl'

    self.fileLoaded.connect(self.updateLabels)
    self.fileLoaded.connect(self.calcReflParams)
    self.fileLoaded.connect(self._applyRoleRegion)
    self.fileLoaded.connect(self.plotActiveTab)
    self.initiateProjectionPlot.connect(self.plot_projections)
    self.initiateReflectivityPlot.connect(self.plot_refl)
    self.initiateReflectivityPlot.connect(self.updateStateFile)

    # open file after GUI is shown
    if '-ipython' in argv:
      self.run_ipython()
    else:
      self.ipython=None
    if len(argv)>0:
      if sys.version_info[0]<3:
        # if non ascii character in filenames interprete it as utf8
        argv=[argi if isinstance(argi, str) else argi.decode('utf8', 'ignore') for argi in argv]
      # delay action to be run within event loop, this allows the error handling to work
      if argv[0][-4:]=='.dat':
        self.trigger('loadExtraction', argv[0])
      elif len(argv)==1:
        if argv[0][-4:]=='.nxs':
          self.trigger('fileOpen', argv[0])
        else:
          self.trigger('openByNumber', argv[0])
      else:
        self.trigger('automaticExtraction', argv)
    else:
      self.ui.numberSearchEntry.setFocus()

  def _updateInstrumentLabels(self):
    '''Update UI labels to match the active instrument terminology.'''
    if instrument.NAME != 'REF_L':
      return
    # Radio buttons for angle trust
    self.ui.trustDANGLE.setText('TwoTheta')
    self.ui.trustSANGLE.setText('Theta')
    # Dataset display labels
    self.ui.label_11.setText('TwoTheta')
    self.ui.label_12.setText('Theta')
    self.ui.label_13.setText('Theta-calc')
    self.ui.label_15.setText(u'TwoTheta\u2080')
    # Tooltips
    tip = ('Overwrite the TwoTheta\u2080 value. '
           'REF_L normally has no offset (0.0).')
    self.ui.label_19.setToolTip(tip)
    self.ui.dangle0Overwrite.setToolTip(tip)
    self.ui.label_15.setToolTip(
      'Two theta offset; for REF_L this is normally 0.0')
    self.ui.datasetDangle0.setToolTip(
      'Two theta offset; for REF_L this is normally 0.0')
    # Reduction table header tooltip (column 11 = TTH)
    item = self.ui.reductionTable.horizontalHeaderItem(11)
    if item is not None:
      item.setToolTip('TwoTheta - TwoTheta\u2080')

  def run_ipython(self):
    '''
      Startup the IPython console within the program.
    '''
    info('Start IPython console')
    try:
      from .ipython_widget import IPythonConsoleQtWidget
    except ImportError:
      info('IPython is not installed, cannot open console.')
      QtWidgets.QMessageBox.information(
          self, 'IPython Console',
          'The IPython console requires the ipython and qtconsole packages.\n'
          'Install them with: pixi add ipython qtconsole ipykernel')
      return
    self.ipython=IPythonConsoleQtWidget(self)
    self.ui.plotTab.addTab(self.ipython, 'IPython')
    self.ui.plotTab.setCurrentIndex(self.ui.plotTab.count()-1)
    self.ipython.namespace['data']=self.active_data
    # exceptions within GUI thread, must be installed by method within that process
    self.trigger('_install_exc')

  def raiseError(self):
    '''
      Just for testing of loggin etc.
    '''
    raise RuntimeError('Test error from GUI')

  def set_debug(self):
    '''
      Switch on debug mode logging during normal execuation.
    '''
    from logging import getLogger, DEBUG
    logger=getLogger()
    logger.setLevel(DEBUG)
    for handler in logger.handlers:
      if handler.__class__.__name__=='FileHandler':
        handler.setLevel(DEBUG)
    info('Logger debug mode is now active')

  def _install_exc(self):
    '''
    Installs excepthook overwrite in GUI process for IPython.
    '''
    sys.excepthook=excepthook_overwrite
    debug('Installed excepthook overwrite')
    # set matplotlib fonts back to default
    from .mplwidget import _set_default_rc
    _set_default_rc()

  @log_input
  def processDelayedTrigger(self, item, args):
    '''
    Calls private method after delay action was
    triggered.
    '''
    attrib=getattr(self, str(item))
    if type(attrib) is type(self.initiateProjectionPlot):
      attrib.emit(*args)
    else:
      attrib(*args)

  # ---- immediate status feedback ------------------------------------------
  def _activity_begin(self, message=None, show_cursor=True):
    '''
    Enter a "busy" scope: show *message* (and, for heavier actions, a wait
    cursor) immediately, and force a repaint so they appear *before* the
    (possibly multi-second, GUI-thread-blocking) work begins.
    ``ExcludeUserInputEvents`` repaints without letting a queued click re-enter
    the handler.

    Scopes nest.  The wait cursor is pushed the first time any scope requests
    it and popped once when the outermost scope exits.  ``show_cursor`` is
    ``False`` for quick/continuous actions (region drags, color-scale tweaks,
    dialog openers): the event loop is blocked during a synchronous slot, so a
    runtime "only after 200 ms" timer can never fire mid-op — instead the
    cursor is gated by action class, which is what keeps quick replots from
    flickering the pointer while genuinely heavy ops still show it.
    '''
    if show_cursor and not self._cursor_active:
      QtWidgets.QApplication.setOverrideCursor(QtGui.QCursor(QtCore.Qt.WaitCursor))
      self._cursor_active=True
    self._busy_depth+=1
    if message:
      self.activity_indicator.show_busy(message)
    app=QtWidgets.QApplication.instance()
    if app is not None:
      app.processEvents(QtCore.QEventLoop.ExcludeUserInputEvents)

  def _activity_end(self, done=u'Complete'):
    '''
    Leave a "busy" scope.  When the outermost scope exits the GUI is idle and
    ready for clicks again: restore the cursor and surface the fading *done*
    message uniformly.
    '''
    if self._busy_depth==0:
      # Unbalanced call — never pop an override cursor we did not push.
      return
    self._busy_depth-=1
    if self._busy_depth==0:
      if self._cursor_active:
        QtWidgets.QApplication.restoreOverrideCursor()
        self._cursor_active=False
      if done:
        self.activity_indicator.show_complete(done)
      # the indicator cleared the status bar: a LIQREF sentence said inside the scope is said once more
      sentence, self._liqref_sentence=self._liqref_sentence, None
      if sentence:
        info(sentence)

  @contextmanager
  def busy(self, message, done=u'Complete', show_cursor=True):
    '''
    Context manager wrapping a long-running handler so the user gets instant
    acknowledgement and a reliable "Complete" when it finishes::

        with self.busy(u'Loading run 12345...'):
            ...slow work...

    Pass ``show_cursor=False`` for quick or dialog-opening actions.  The
    ``finally`` guarantees the scope (and the wait cursor) is released even if
    the body raises.
    '''
    self._activity_begin(message, show_cursor=show_cursor)
    try:
      yield
    finally:
      self._activity_end(done)

  def _activity_transient(self, message):
    '''
    Coalesced status for high-frequency inputs (spinbox drags, color-scale
    tweaks, folder rescans).  Shows *message* immediately (no wait cursor) and,
    once the input stops for the indicator's settle window, surfaces a fading
    "Complete" — so a drag does not flash "Complete" on every value change.
    Never opens a busy scope, so it is safe to call from rapid valueChanged
    slots and never interferes with nested ``busy`` depth counting.
    '''
    self.activity_indicator.busy_until_idle(message)
    app=QtWidgets.QApplication.instance()
    if app is not None:
      app.processEvents(QtCore.QEventLoop.ExcludeUserInputEvents)

  def connect_plot_events(self):
    '''
    Connect matplotlib mouse events.
    '''
    for plot in [self.ui.xy_pp, self.ui.xy_mp, self.ui.xy_pm, self.ui.xy_mm,
           self.ui.xtof_pp, self.ui.xtof_mp, self.ui.xtof_pm, self.ui.xtof_mm,
           self.ui.xy_overview, self.ui.xtof_overview,
           self.ui.x_project, self.ui.y_project, self.ui.refl]:
      plot.canvas.mpl_connect('motion_notify_event', self.plotMouseEvent)
    for plot in [self.ui.xy_pp, self.ui.xy_mp, self.ui.xy_pm, self.ui.xy_mm,
                 self.ui.xtof_pp, self.ui.xtof_mp, self.ui.xtof_pm, self.ui.xtof_mm,
                 self.ui.xy_overview, self.ui.xtof_overview]:
      plot.canvas.mpl_connect('scroll_event', self.changeColorScale)
    self.ui.x_project.canvas.mpl_connect('motion_notify_event', self.plotPickX)
    self.ui.x_project.canvas.mpl_connect('button_press_event', self.plotPickX)
    self.ui.x_project.canvas.mpl_connect('button_release_event', self.plotRelese)
    self.ui.y_project.canvas.mpl_connect('motion_notify_event', self.plotPickY)
    self.ui.y_project.canvas.mpl_connect('button_press_event', self.plotPickY)
    self.ui.y_project.canvas.mpl_connect('button_release_event', self.plotRelese)
    self.ui.refl.canvas.mpl_connect('scroll_event', self.scaleOnPlot)
    self.ui.xy_overview.canvas.mpl_connect('button_press_event', self.plotPickXY)
    self.ui.xy_overview.canvas.mpl_connect('motion_notify_event', self.plotPickXY)
    self.ui.xy_overview.canvas.mpl_connect('button_release_event', self.plotRelese)
    self.ui.xtof_overview.canvas.mpl_connect('button_press_event', self.plotPickXToF)
    self.ui.xtof_overview.canvas.mpl_connect('motion_notify_event', self.plotPickXToF)
    self.ui.xtof_overview.canvas.mpl_connect('button_release_event', self.plotRelese)

  def get_script_info(self, sfile):
    '''
    Compile a python file and extract script information to be used.
    '''
    debug(u'Reding script file %s.'%sfile)
    with open(sfile, 'r') as _fh:
      stxt=_fh.read()
    try:
      code=compile(stxt, sfile, 'exec')
    except Exception:
      debug('Error in script:', exc_info=True)
      return None
    try:
      script_info=[sline.strip('# ') for sline in stxt.splitlines()[1:4]]
      if script_info[0]!=('QuickNXS script version '+misc.SCRIPT_VERSION):
        return None
      name=script_info[1].split('Name:', 1)[1].strip()
      info=script_info[2].split('Info:', 1)[1].strip()
    except Exception:
      debug("Can't parse script header:", exc_info=True)
      return None
    else:
      return (name, info, code)


  @log_input
  def fileOpen(self, filename, do_plot=True):
    '''
    Open a new datafile and plot the data.
    '''
    folder, base=os.path.split(filename)
    # Show "Loading X..." + wait cursor *before* the read/plot blocks the GUI.
    with self.busy(u'Loading %s...'%base):
      if folder!=self.active_folder:
        self.onPathChanged(base, folder)
      else:
        self.updateFileList(base, folder)
      self.active_file=base

      if base.endswith('event.nxs') or base.endswith('.nxs.h5'):
        tottime=time_from_header(os.path.join(folder, base))
        if tottime is not None and 0 < tottime < 1e20:
          self.ui.eventTotalTimeLabel.setText(u"(%i min)"%(tottime/60))
      if base.endswith('event.nxs') and self.ui.eventSplit.isChecked():
        event_split_bins=self.ui.eventSplitItems.value()
        event_split_index=self.ui.eventSplitIndex.value()-1
      else:
        event_split_bins=None
        event_split_index=0

      self._norm_selected=None
      info(u"Reading file %s..."%(filename))
      data=NXSData(filename,
            bin_type=self.ui.eventBinMode.currentIndex(),
            bins=self.ui.eventTofBins.value(),
            callback=self.updateEventReadout,
            event_split_bins=event_split_bins,
            event_split_index=event_split_index)
      self._fileOpenDone(data, filename, do_plot)

  @log_input
  def fileOpenSum(self, filenames, do_plot=True):
    '''
    Open and sum up several datafiles and plot the data.
    '''
    folder, base=os.path.split(filenames[0])
    with self.busy(u'Loading and summing %i files...'%len(filenames)):
      if folder!=self.active_folder:
        self.onPathChanged(base, folder)
      self.active_file=base
      info(u"Reading files %s..."%(filenames[0]))
      try:
        data=NXSMultiData(filenames,
              bin_type=self.ui.eventBinMode.currentIndex(),
              bins=self.ui.eventTofBins.value(),
              callback=self.updateEventReadout)
      except Exception:
        warning('Could not open files to sum them up:', exc_info=True)
        return
      self._fileOpenDone(data, filenames[0], do_plot)

  @log_call
  def _fileOpenDone(self, data=None, filename=None, do_plot=None):
    base=os.path.basename(filename)
    if data is None:
      error('Failed to load file: %s'%base)
      self.ui.currentChannel.setText(u'<b>!!!NO DATA IN FILE %s!!!</b>'%base)
      return
    self.channels=data.keys()

    currentChannel=0
    for i in range(12):
      if getattr(self.ui, 'selectedChannel%i'%i).isChecked():
        currentChannel=i

    if currentChannel<len(self.channels):
      self.active_channel=self.channels[currentChannel]
    else:
      self.active_channel=self.channels[0]
      self.ui.selectedChannel0.setChecked(True)
    for i, channel in enumerate(self.channels):
      getattr(self.ui, 'selectedChannel%i'%i).show()
      getattr(self.ui, 'selectedChannel%i'%i).setText(channel)
    for i in range(len(self.channels), 12):
      getattr(self.ui, 'selectedChannel%i'%i).hide()
    self.active_data=data
    try:
      self.last_mtime=os.path.getmtime(filename)
    except OSError:
      pass
    info(u"%s loaded"%(filename))
    self.cache_indicator.setText('Cache Size: %.1fMB'%(NXSData.get_cachesize()/1024.**2))

    norm=self.getNorm()
    self.auto_change_active=True
    if self.ui.fanReflectivity.isChecked():
      self.ui.rangeStart.setValue(self.cut_areas['fan'][0])
      self.ui.rangeEnd.setValue(self.cut_areas['fan'][1])
    elif norm in self.cut_areas:
      self.ui.rangeStart.setValue(self.cut_areas[norm][0])
      self.ui.rangeEnd.setValue(self.cut_areas[norm][1])
    else:
      self.ui.rangeStart.setValue(0)
      self.ui.rangeEnd.setValue(0)
    self.auto_change_active=False

    self.fileLoaded.emit()
    if do_plot:
      self.initiateProjectionPlot.emit(False)
      self.initiateReflectivityPlot.emit(False)

  def live_open(self):
    '''
    Load data from current run stored in special xml format. Use binning from any direct
    beam measurement available.
    '''
    tof_overwrite=None
    if self.active_data is not None:
      tof_overwrite=self.active_data[0].tof_edges
    info(u"Reading Live Data...")
    with self.busy(u'Reading live data...'):
      data=XMLData(instrument.LIVE_DATA,
                   event_tof_overwrite=tof_overwrite,
                   bin_type=self.ui.eventBinMode.currentIndex(),
                   bins=self.ui.eventTofBins.value(),
                   callback=self.updateEventReadout,
                   use_caching=False,
                   )
      self._fileOpenDone(data, 'LiveData', do_plot=True)

  def empty_cache(self):
    """
    Empty the NXSData readout cache.
    """
    NXSData._cache=[]
    self.cache_indicator.setText('Cache Size: 0.0MB')

####### Plot related methods
  @log_call
  def plotActiveTab(self):
    '''
    Select the appropriate function to plot all visible images.
    '''
    if self.auto_change_active or not self.active_data:
      return
    color=str(self.ui.color_selector.currentText())
    if color!=self.color and self.color is not None:
      self.color=color
      plots=[self.ui.xy_pp, self.ui.xy_mp, self.ui.xy_pm, self.ui.xy_mm,
             self.ui.xtof_pp, self.ui.xtof_mp, self.ui.xtof_pm, self.ui.xtof_mm,
             self.ui.xy_overview, self.ui.xtof_overview]
      for plot in plots:
        plot.clear_fig()
    elif self.color is None:
      self.color=color
    idx=self.ui.plotTab.currentIndex()
    if idx!=4 and self._gisansThread:
      self._gisansThread.finished.disconnect()
      self._gisansThread.terminate()
      self._gisansThread.wait(100)
      self._gisansThread=None
    if idx==4:
      # GISANS computes in a background thread and draws later in
      # _plot_gisans, so it manages its own status (no wait cursor here — the
      # GUI stays responsive while the thread runs).
      self.plot_gisans()
      return
    # Synchronous tabs freeze the GUI for the whole draw; announce the action
    # immediately so the click feels acknowledged, and signal "Complete" when
    # the plot is up and the GUI accepts clicks again.
    messages={0: u'Plotting overview...',
              1: u'Plotting X vs Y...',
              2: u'Plotting X vs ToF...',
              3: u'Rendering off-specular preview...',
              5: u'Reading instrument log...'}
    with self.busy(messages.get(idx, u'Plotting...')):
      if idx==0:
        self.plot_overview()
      elif idx==1:
        self.plot_xy()
      elif idx==2:
        self.plot_xtof()
      elif idx==3:
        self.plot_offspec()
      elif idx==5:
        self.update_daslog()

  @log_call
  def plot_overview(self):
    '''
    X vs. Y and X vs. Tof for main channel.
    '''
    data=self.active_data[self.active_channel]
    if data.total_counts==0:
      self.ui.xy_overview.clear()
      self.ui.xtof_overview.clear()

      self.ui.xy_overview.draw()
      self.ui.xtof_overview.draw()
      return
    xy=data.xydata
    xtof=data.xtofdata
    ref_norm=self.getNorm()
    if self.ui.normalizeXTof.isChecked() and self._not_for_liqref('normalized image', dataset_only=True):
      ref_norm=None
    if self.ui.normalizeXTof.isChecked() and ref_norm is not None:
      ref_norm=ref_norm.Rraw
      # normalize ToF dataset for wavelength distribution
      ref_norm=where(ref_norm>0., ref_norm, 1.)
      xtof=xtof.astype(float)/ref_norm[newaxis, :]
    xy_imin=xy[xy>0].min()
    xy_imax=xy.max()
    tof_imin=xtof[xtof>0].min()
    tof_imax=xtof.max()

    # for lines of the current extraction area
    x_peak=self.ui.refXPos.value()
    x_width=self.ui.refXWidth.value()
    y_pos=self.ui.refYPos.value()
    y_width=self.ui.refYWidth.value()
    bg_pos=self.ui.bgCenter.value()
    bg_width=self.ui.bgWidth.value()

    # XY plot
    if self.ui.tthPhi.isChecked():
      rad_per_pixel=data.det_size_x/data.dist_sam_det/data.xydata.shape[1]
      phi_range=xy.shape[0]*rad_per_pixel*180./pi
      tth_range=xy.shape[1]*rad_per_pixel*180./pi
      phi0=self.ui.refYPos.value()*rad_per_pixel*180./pi
      tth0=(data.dangle-data.dangle0)-(xy.shape[1]-data.dpix)*rad_per_pixel*180./pi
      self.ui.xy_overview.clear()
      if self.overview_lines is None:
        self.overview_lines=[]
      else:
        self.overview_lines=self.overview_lines[-2:]

      self.ui.xy_overview.imshow(xy, log=self.ui.logarithmic_colorscale.isChecked(),
                               aspect='auto', cmap=self.color, origin='lower',
                               extent=[tth_range+tth0, tth0, phi0, phi0-phi_range])
      self.ui.xy_overview.set_xlabel(u'2$\\Theta{}$ [°]')
      self.ui.xy_overview.set_ylabel(u'$\\phi{}$ [°]')
      self.ui.xy_overview.cplot.set_clim([xy_imin, xy_imax])
    else:
      self.ui.xy_overview.imshow(xy, log=self.ui.logarithmic_colorscale.isChecked(),
                               aspect='auto', cmap=self.color, origin='lower')
      first, second=self._pixel_labels(data)
      self.ui.xy_overview.set_xlabel(first)
      self.ui.xy_overview.set_ylabel(second)
      self.ui.xy_overview.cplot.set_clim([xy_imin, xy_imax])

      if self.overview_lines is None or len(self.overview_lines)==2:
        x1=self.ui.xy_overview.canvas.ax.axvline(x_peak-x_width/2., color='#aa0000')
        x2=self.ui.xy_overview.canvas.ax.axvline(x_peak+x_width/2., color='#aa0000')
        y1=self.ui.xy_overview.canvas.ax.axhline(y_pos-y_width/2., color='#00aa00')
        y2=self.ui.xy_overview.canvas.ax.axhline(y_pos+y_width/2., color='#00aa00')
        if self.overview_lines is not None:
          self.overview_lines=[x1, x2, y1, y2]+self.overview_lines
        else:
          self.overview_lines=[x1, x2, y1, y2]
      else:
        self.overview_lines[0].set_xdata([x_peak-x_width/2., x_peak-x_width/2.])
        self.overview_lines[1].set_xdata([x_peak+x_width/2., x_peak+x_width/2.])
        self.overview_lines[2].set_ydata([y_pos-y_width/2., y_pos-y_width/2.])
        self.overview_lines[3].set_ydata([y_pos+y_width/2., y_pos+y_width/2.])
    # XToF plot
    if self.ui.xLamda.isChecked():
      self.ui.xtof_overview.imshow(xtof[::-1], log=self.ui.logarithmic_colorscale.isChecked(),
                                   aspect='auto', cmap=self.color,
                                   extent=[data.lamda[0], data.lamda[-1], 0, data.x.shape[0]-1])
      self.ui.xtof_overview.set_xlabel(u'$\\lambda{}$ [Å]')
    else:
      self.ui.xtof_overview.imshow(xtof[::-1], log=self.ui.logarithmic_colorscale.isChecked(),
                                   aspect='auto', cmap=self.color,
                                   extent=[data.tof[0]*1e-3, data.tof[-1]*1e-3, 0, data.x.shape[0]-1])
      self.ui.xtof_overview.set_xlabel(u'ToF [ms]')
    self.ui.xtof_overview.set_ylabel(self._pixel_labels(data)[0])
    if len(self.overview_lines) in [0, 4]:
      x3=self.ui.xtof_overview.canvas.ax.axhline(x_peak-x_width/2., color='#aa0000')
      x4=self.ui.xtof_overview.canvas.ax.axhline(x_peak+x_width/2., color='#aa0000')
      x5=self.ui.xtof_overview.canvas.ax.axhline(bg_pos-bg_width/2., color='black')
      x6=self.ui.xtof_overview.canvas.ax.axhline(bg_pos+bg_width/2., color='black')
      self.overview_lines+=[x3, x4, x5, x6]
    else:
      self.overview_lines[-4].set_ydata([x_peak-x_width/2., x_peak-x_width/2.])
      self.overview_lines[-3].set_ydata([x_peak+x_width/2., x_peak+x_width/2.])
      self.overview_lines[-2].set_ydata([bg_pos-bg_width/2., bg_pos-bg_width/2.])
      self.overview_lines[-1].set_ydata([bg_pos+bg_width/2., bg_pos+bg_width/2.])
    self.ui.xtof_overview.cplot.set_clim([tof_imin, tof_imax])
    self._draw_band_lines()

    if self.ui.show_colorbars.isChecked() and self.ui.xy_overview.cbar is None:
      self.ui.xy_overview.cbar=self.ui.xy_overview.canvas.fig.colorbar(self.ui.xy_overview.cplot)
      self.ui.xtof_overview.cbar=self.ui.xtof_overview.canvas.fig.colorbar(self.ui.xtof_overview.cplot)
    self.ui.xy_overview.draw()
    self.ui.xtof_overview.draw()

  @log_call
  def plot_xy(self):
    '''
    X vs. Y plots for all channels.
    '''
    plots=[self.ui.xy_pp, self.ui.xy_mm, self.ui.xy_pm, self.ui.xy_mp]
    for i in range(len(self.active_data), 4):
      if plots[i].cplot is not None:
        plots[i].clear()
        plots[i].draw()
    imin=1e20
    imax=1e-20
    xynormed=[]
    for dataset in self.active_data[:4]:
      d=dataset.xydata/dataset.proton_charge
      xynormed.append(d)
      if dataset.total_counts==0:
        continue
      imin=min(imin, d[d>0].min())
      imax=max(imax, d.max())

    if len(xynormed)>1:
      self.ui.frame_xy_mm.show()
      if len(xynormed)==4:
        self.ui.frame_xy_sf.show()
      else:
        self.ui.frame_xy_sf.hide()
    else:
      self.ui.frame_xy_mm.hide()
      self.ui.frame_xy_sf.hide()

    for i, datai in enumerate(xynormed):
      if self.active_data[i].total_counts==0:
        continue
      if self.ui.tthPhi.isChecked():
        plots[i].clear()
        rad_per_pixel=dataset.det_size_x/dataset.dist_sam_det/dataset.xydata.shape[1]
        phi_range=datai.shape[0]*rad_per_pixel*180./pi
        tth_range=datai.shape[1]*rad_per_pixel*180./pi
        phi0=self.ui.refYPos.value()*rad_per_pixel*180./pi
        tth0=(dataset.dangle-dataset.dangle0)-(datai.shape[1]-dataset.dpix)*rad_per_pixel*180./pi

        plots[i].imshow(datai, log=self.ui.logarithmic_colorscale.isChecked(), imin=imin, imax=imax,
                             aspect='auto', cmap=self.color, origin='lower',
                             extent=[tth_range+tth0, tth0, phi0, phi0-phi_range])
        plots[i].set_xlabel(u'2$\\Theta{}$ [°]')
        plots[i].set_ylabel(u'$\\phi{}$ [°]')
      else:
        plots[i].imshow(datai, log=self.ui.logarithmic_colorscale.isChecked(), imin=imin, imax=imax,
                             aspect='auto', cmap=self.color, origin='lower')
        first, second=self._pixel_labels(self.active_data[i])
        plots[i].set_xlabel(first)
        plots[i].set_ylabel(second)
      plots[i].set_title(self.channels[i])
      if plots[i].cplot is not None:
        plots[i].cplot.set_clim([imin, imax])
      if plots[i].cplot is not None and self.ui.show_colorbars.isChecked() and plots[i].cbar is None:
        plots[i].cbar=plots[i].canvas.fig.colorbar(plots[i].cplot)
      plots[i].draw()

  @log_call
  def plot_xtof(self):
    '''
    X vs. ToF plots for all channels.
    '''
    imin=1e20
    imax=1e-20
    xtofnormed=[]
    ref_norm=self.getNorm()
    if self.ui.normalizeXTof.isChecked() and self._not_for_liqref('normalized image', dataset_only=True):
      ref_norm=None
    if ref_norm is not None:
      ref_norm=ref_norm.Rraw
      ref_norm=where(ref_norm>0, ref_norm, 1.)

    for dataset in self.active_data[:4]:
      d=dataset.xtofdata/dataset.proton_charge
      if self.ui.normalizeXTof.isChecked() and ref_norm is not None:
        # normalize all datasets for wavelength distribution
        d=d/ref_norm[newaxis, :]
      xtofnormed.append(d)
      if dataset.total_counts==0:
        continue
      imin=min(imin, d[d>0].min())
      imax=max(imax, d.max())
    lamda=self.active_data[self.active_channel].lamda
    tof=self.active_data[self.active_channel].tof

    plots=[self.ui.xtof_pp, self.ui.xtof_mm, self.ui.xtof_pm, self.ui.xtof_mp]
    for i in range(len(self.active_data), 4):
      if plots[i].cplot is not None:
        plots[i].clear()
        plots[i].draw()

    if len(xtofnormed)>1:
      self.ui.frame_xtof_mm.show()
      if len(xtofnormed)==4:
        self.ui.frame_xtof_sf.show()
      else:
        self.ui.frame_xtof_sf.hide()
    else:
      self.ui.frame_xtof_mm.hide()
      self.ui.frame_xtof_sf.hide()
    for i, datai in enumerate(xtofnormed):
      if self.active_data[i].total_counts==0:
        continue
      if self.ui.xLamda.isChecked():
        plots[i].imshow(datai[::-1], log=self.ui.logarithmic_colorscale.isChecked(), imin=imin, imax=imax,
                             aspect='auto', cmap=self.color, extent=[lamda[0], lamda[-1], 0, datai.shape[0]-1])
        plots[i].set_xlabel(u'$\\lambda{}$ [Å]')
      else:
        plots[i].imshow(datai[::-1], log=self.ui.logarithmic_colorscale.isChecked(), imin=imin, imax=imax,
                             aspect='auto', cmap=self.color, extent=[tof[0]*1e-3, tof[-1]*1e-3, 0, datai.shape[0]-1])
        plots[i].set_xlabel(u'ToF [ms]')
      plots[i].set_title(self.channels[i])
      plots[i].set_ylabel(self._pixel_labels(self.active_data[i])[0])
      if plots[i].cplot is not None:
        plots[i].cplot.set_clim([imin, imax])
      if plots[i].cplot is not None and self.ui.show_colorbars.isChecked() and plots[i].cbar is None:
        plots[i].cbar=plots[i].canvas.fig.colorbar(plots[i].cplot)
      plots[i].draw()

  @log_call
  def plot_projections(self, preserve_lim=False):
    '''
    Create projections of the data on the x and y axes.
    The x-projection can also be done be means of quantile calculation,
    which means that the ToF intensities are calculation which are
    exceeded by a certain number of points. This can be helpful to better
    separate the specular reflection from bragg-sheets
    '''
    if self.active_data is None:
      return
    data=self.active_data[self.active_channel]
    if data.total_counts==0:
      self.ui.x_project.clear()
      self.ui.x_project.draw()
      self.ui.y_project.clear()
      self.ui.y_project.draw()
      return

    xproj=data.xdata
    yproj=data.ydata

    x_peak=self.ui.refXPos.value()
    x_width=self.ui.refXWidth.value()
    y_pos=self.ui.refYPos.value()
    y_width=self.ui.refYWidth.value()
    bg_pos=self.ui.bgCenter.value()
    bg_width=self.ui.bgWidth.value()

    if preserve_lim:
      xview=self.ui.x_project.canvas.ax.axis()
      yview=self.ui.y_project.canvas.ax.axis()
    xxlim=(0, len(xproj)-1)
    xylim=(xproj[xproj>0].min(), xproj.max()*2)
    yxlim=(0, len(yproj)-1)
    yylim=(yproj[yproj>0].min(), yproj.max()*2)

    if self._x_projection is None or len(self._x_projection.get_xdata())!=xproj.shape[0]:
      self.ui.x_project.clear_fig()
      self.ui.y_project.clear_fig()
      self._x_projection=self.ui.x_project.plot(xproj, color='blue')[0]
      self.ui.x_project.set_ylabel(u'I$_{max}$')
      xpos=self.ui.x_project.canvas.ax.axvline(x_peak, color='black')
      xleft=self.ui.x_project.canvas.ax.axvline(x_peak-x_width/2., color='red')
      xright=self.ui.x_project.canvas.ax.axvline(x_peak+x_width/2., color='red')
      xleft_bg=self.ui.x_project.canvas.ax.axvline(bg_pos-bg_width/2., color='black')
      xright_bg=self.ui.x_project.canvas.ax.axvline(bg_pos+bg_width/2., color='black')

      self._y_projection=self.ui.y_project.plot(yproj, color='blue')[0]
      self.ui.y_project.set_ylabel(u'I$_{max}$')
      yreg_left=self.ui.y_project.canvas.ax.axvline(y_pos-y_width/2., color='green')
      yreg_right=self.ui.y_project.canvas.ax.axvline(y_pos+y_width/2., color='green')
      ybg=self.ui.y_project.canvas.ax.axhline(self.y_bg, color='black')
      self.proj_lines=(xleft, xpos, xright, xleft_bg, xright_bg, yreg_left, yreg_right, ybg)
    else:
      self._x_projection.set_ydata(xproj)
      self._y_projection.set_ydata(yproj)
      lines=self.proj_lines
      lines[0].set_xdata([x_peak-x_width/2., x_peak-x_width/2.])
      lines[1].set_xdata([x_peak, x_peak])
      lines[2].set_xdata([x_peak+x_width/2., x_peak+x_width/2.])
      lines[3].set_xdata([bg_pos-bg_width/2., bg_pos-bg_width/2.])
      lines[4].set_xdata([bg_pos+bg_width/2., bg_pos+bg_width/2.])
      lines[5].set_xdata([y_pos-y_width/2., y_pos-y_width/2.])
      lines[6].set_xdata([y_pos+y_width/2., y_pos+y_width/2.])
      lines[7].set_ydata([self.y_bg, self.y_bg])
    # the axes' names at each drawing, not only where the figures are made (K9, B2)
    first, second=self._pixel_labels(data)
    self.ui.x_project.set_xlabel(first)
    self.ui.y_project.set_xlabel(second)
    self._draw_band_lines()
    if preserve_lim:
      self.ui.x_project.canvas.ax.axis(xview)
      self.ui.y_project.canvas.ax.axis(yview)
    if self.ui.logarithmic_y.isChecked():
      self.ui.x_project.set_yscale('log')
      self.ui.y_project.set_yscale('log')
    else:
      self.ui.x_project.set_yscale('linear')
      self.ui.y_project.set_yscale('linear')
    self.ui.x_project.canvas.ax.set_xlim(*xxlim)
    self.ui.x_project.canvas.ax.set_ylim(*xylim)
    self.ui.y_project.canvas.ax.set_xlim(*yxlim)
    self.ui.y_project.canvas.ax.set_ylim(*yylim)

    self.ui.x_project.draw()
    self.ui.y_project.draw()

  def _not_for_liqref(self, feature, dataset_only=False):
    '''
    True where a feature of the window is not available for LIQREF: the active dataset is LIQREF's, or the window's
    result is a LIQREF result. The feature's sentence (``liqref.model.NOT_AVAILABLE``) is then said at INFO, in the
    status bar and without a dialog, and the caller returns. ``dataset_only`` is for the callers that run, for a newly
    opened file, before ``calc_refl`` has made its result (the ``fileLoaded`` signal, ``automaticExtraction``): there
    ``self.refl`` is still the last file's. The dataset looked at is the file's first channel: every channel of a
    file is of its instrument, and ``loadExtraction`` sets ``active_data`` without a channel of it being active.
    '''
    data=self.active_data[0] if self.active_data is not None and len(self.active_data)>0 else None
    if not (results.is_liqref(data) or (not dataset_only and isinstance(self.refl, LiqrefReflectivity))):
      return False
    self._say_liqref(NOT_AVAILABLE[feature])
    return True

  def _say_liqref(self, sentence):
    '''
    Say a LIQREF sentence (one of ``liqref.model.NOT_AVAILABLE``, or a LIQREF result's own) at INFO: the status bar,
    no dialog. Inside a busy scope it is remembered (the last one), because the indicator clears the status bar when
    the outermost scope ends; ``_activity_end`` says it once more then. Outside a scope nothing is remembered.
    '''
    info(sentence)
    if self._busy_depth>0:
      self._liqref_sentence=sentence

  def _pixel_labels(self, dataset):
    '''
    The labels of the two axes in pixels, the first's and the second's: for a LIQREF dataset, turned in the reader, the
    detector's y and x (K9, B2).
    '''
    if results.is_liqref(dataset):
      return u'detector y [pix]', u'detector x [pix]'
    return u'x [pix]', u'y [pix]'

  def _form_texts(self, liqref):
    '''
    The texts of the form's two band rows (text and tooltip) and of the background's checkbox, each time a file becomes
    active (K9, B2): the detector's names for a LIQREF dataset, the form's own otherwise.
    '''
    if liqref:
      texts=((u'Det Y', u'Detector Y pixel window: the axis LIQREF resolves along'),
             (u'Det X', u"Detector X pixel window: LIQREF's low-resolution range"), u'BG Det Y')
    else:
      texts=self._form_own
    (x_text, x_tip), (y_text, y_tip), bg_text=texts
    self.ui.label_4.setText(x_text)
    self.ui.label_4.setToolTip(x_tip)
    self.ui.label_3.setText(y_text)
    self.ui.label_3.setToolTip(y_tip)
    self.ui.bgActive.setText(bg_text)

  def _band_mode(self):
    '''
    Sequence mode or window mode, decided for the dataset looked at (K9, B6). ``calcReflParams`` asks it first, for
    every dataset; it is the one place that puts the model's bands into the fields, and a work item that changes the
    model's recipe asks it again. True in sequence mode (the dataset looked at is a LIQREF dataset, and its run a run
    of the window's model's sequence): the run's bands are shown and said, and nothing is written to the model.
    Otherwise the mode is left, where it was the sequence's.
    '''
    self._table_mode()
    self._fill_settings_panel()
    data=self.active_data[0] if self.active_data is not None and len(self.active_data)>0 else None
    liqref=results.is_liqref(data)
    self._form_texts(liqref)
    run=data.number if liqref else None
    shown=self.liqref.bands(run) if liqref else None
    if shown is None:
      self._leave_band_mode()
      return False
    if self._band_run is None:
      self._own_band_values=self._band_values()
    self._band_run=run
    self._band_drag=None
    self._show_bands(shown)
    self._say_bands(run)
    return True

  def _fill_settings_panel(self):
    '''
    The settings panel (K8, B6): the sequence's where K7's table is the sequence's (the model's settings, the factors
    the library used and the count of angles); blank otherwise, and nothing done where it is blank already.
    '''
    if self._table_sequence:
      self.liqrefSettings.fill(self.liqref.sequence_settings(), self.liqref.factors_used(), len(self.liqref.angles()))
      self._settings_blank=False
    elif not self._settings_blank:
      self.liqrefSettings.fill(None, None, 0)
      self._settings_blank=True

  def _sequence_setting_asked(self, member, value):
    '''
    A setting of the panel changed by the user (K8, B7): where the panel is not the sequence's, it is filled (blank) and
    nothing else is done; a field's text read through ``settings.typed``; ``Model.set_sequence_setting``; refused: the
    refusal said, the panel filled, nothing drawn; equal: the panel filled; changed: the panel filled, the sentence said
    through ``_say_change`` and the drawing asked for.
    '''
    if not self._table_sequence:
      self._fill_settings_panel()
      return
    before=self.liqref.sequence_settings()
    try:
      if member in ('limit', 'qbin', 'width', 'timebin', 'wavelength'):
        value=liqref_settings.typed(member, value)
      after=self.liqref.set_sequence_setting(member, value)
    except LiqrefError as error:
      self._say_liqref(u'LIQREF: %s is not changed: %s'%(liqref_settings.WORDS.get(member, member), error))
      self._fill_settings_panel()
      return
    self._fill_settings_panel()
    if getattr(after, member)==getattr(before, member):
      return
    self._say_change(liqref_settings.said(list(self.liqref.recipe.runs), member, getattr(before, member),
                                          getattr(after, member)))
    self.trigger('initiateReflectivityPlot', False)

  def _table_mode(self):
    '''
    The reduction table's content, decided for the dataset looked at (K7, B5): the sequence's where that dataset is
    LIQREF's and the model holds a sequence; MAGREF's otherwise. Entering keeps MAGREF's column count, header items, row
    count and cells' items, taken out of the widget, disables "Clear List" and shows the two actions that move an
    angle; the sequence's table is then filled (B6). Leaving, only where the table is the sequence's, puts the kept
    items back, the same objects. Under ``auto_change_active``. True where the table is the sequence's.
    '''
    data=self.active_data[0] if self.active_data is not None and len(self.active_data)>0 else None
    if not (results.is_liqref(data) and self.liqref.angles()):
      self._table_to_magref()
      return False
    old=self.auto_change_active
    self.auto_change_active=True
    try:
      if not self._table_sequence:
        table=self.ui.reductionTable
        columns, count=table.columnCount(), table.rowCount()
        self._table_kept=(columns, [table.takeHorizontalHeaderItem(column) for column in range(columns)], count,
                          dict(((row, column), table.takeItem(row, column)) for row in range(count)
                               for column in range(columns)))
        table.setRowCount(0)
        self.ui.actionClear.setEnabled(False)
        self.ui.actionClear.setToolTip(u'Clear List is not available for a LIQREF sequence: Remove takes an angle '
                                       u'out.')
        self.actionMoveAngleUp.setVisible(True)
        self.actionMoveAngleDown.setVisible(True)
        self._table_sequence=True
      self._fill_sequence_table()
    finally:
      self.auto_change_active=old
    return True

  def _table_to_magref(self):
    '''The table made MAGREF's again where it is the sequence's: the kept items put back (K7, B5, "Left").'''
    if not self._table_sequence:
      return
    old=self.auto_change_active
    self.auto_change_active=True
    try:
      table=self.ui.reductionTable
      table.setRowCount(0)
      columns, headers, count, cells=self._table_kept
      table.setColumnCount(columns)
      for column, header in enumerate(headers):
        table.setHorizontalHeaderItem(column, header)
      table.setRowCount(count)
      for (row, column), item in cells.items():
        if item is not None:
          table.setItem(row, column, item)
      self.ui.actionClear.setEnabled(True)
      self.ui.actionClear.setToolTip(self._clear_tip)
      self.actionMoveAngleUp.setVisible(False)
      self.actionMoveAngleDown.setVisible(False)
      self._table_sequence, self._table_kept=False, None
    finally:
      self.auto_change_active=old

  def _fill_sequence_table(self):
    '''
    The sequence's table (K7, B6): a row for each angle, fifteen columns, one value in a cell; a member not taken shown
    empty and not typed; the row of the run looked at in bold; the current cell kept where its row is still there.
    '''
    table=self.ui.reductionTable
    current=(table.currentRow(), table.currentColumn())
    angles=self.liqref.angles()
    table.setColumnCount(len(SEQUENCE_COLUMNS))
    tips={u'Scale': u'The factor asked for this angle (ScaleFactor). With scaling between angles on, the library '
                    u'multiplies it by the factor it finds against the angle before.',
          u'Method': u'One of: %s.'%u', '.join(liqref_sequence.methods())}
    for name in (u'Bg 1', u'Bg 2', u'Bg 3', u'Bg 4'):
      tips[name]=(u"The background's four bounds, as the sequence holds them: the library sorts them, and puts the "
                  u"peak's ends where two are 0.")
    for column, (header, _member, _index) in enumerate(SEQUENCE_COLUMNS):
      item=QtWidgets.QTableWidgetItem(header)
      if header in tips:
        item.setToolTip(tips[header])
      table.setHorizontalHeaderItem(column, item)
    table.setRowCount(len(angles))
    for angle in angles:
      self._fill_sequence_row(angle)
    if 0<=current[0]<table.rowCount():
      table.setCurrentCell(current[0], max(current[1], 0))

  def _fill_sequence_row(self, angle):
    '''One row of the sequence's table from one angle (K7, B6).'''
    table=self.ui.reductionTable
    data=self.active_data[0] if self.active_data is not None and len(self.active_data)>0 else None
    looked=angle.run is not None and data is not None and data.number==angle.run
    for column, (_header, member, index) in enumerate(SEQUENCE_COLUMNS):
      value=angle.position if member is None else getattr(angle, member)
      item=QtWidgets.QTableWidgetItem()
      if member=='subtract':
        item.setFlags(QtCore.Qt.ItemIsEnabled|(QtCore.Qt.ItemIsUserCheckable if value is not None else
                                               QtCore.Qt.NoItemFlags))
        if value is not None:
          item.setCheckState(QtCore.Qt.Checked if value else QtCore.Qt.Unchecked)
      elif member is None:
        item.setText(liqref_sequence.text(value))
        item.setFlags(QtCore.Qt.ItemIsEnabled|QtCore.Qt.ItemIsSelectable)
      elif value is None and member!='run':
        item.setFlags(QtCore.Qt.ItemIsEnabled|QtCore.Qt.ItemIsSelectable)
      else:
        if index is not None:
          value=value[index]
        item.setText(value if isinstance(value, str) else liqref_sequence.text(value))
        item.setFlags(QtCore.Qt.ItemIsEnabled|QtCore.Qt.ItemIsSelectable|QtCore.Qt.ItemIsEditable)
      if member is not None and member!='run' and getattr(angle, member) is None:
        item.setToolTip(u"Not shown: the sequence's settings hold no value the window takes here.")
      if looked and column<2:
        font=item.font()
        font.setBold(True)
        item.setFont(font)
      table.setItem(angle.position-1, column, item)

  def _say_change(self, sentence):
    '''
    The sentence of a change the model wrote, at INFO (K7, B9): where the drawing it asks for will reduce (the model's
    ``will_reduce`` for the run looked at), it is remembered as one said inside a busy scope is, so that the end of
    K10's scope says it once more; otherwise it is said once.
    '''
    self._say_liqref(sentence)
    data=self.active_data[0] if self.active_data is not None and len(self.active_data)>0 else None
    if data is not None and self.liqref.will_reduce(data.number):
      self._liqref_sentence=sentence

  @staticmethod
  def _member_text(member, value):
    '''A member's value as the sentence of a change says it (K7, B9).'''
    if member=='run':
      return u'none' if value is None else liqref_sequence.text(value)
    if value is None:
      return u'none'
    if member in ('peak', 'tof'):
      return u'%s to %s'%tuple(liqref_sequence.text(number) for number in value)
    if member=='background':
      return u', '.join(liqref_sequence.text(number) for number in value)
    if member=='subtract':
      return u'on' if value else u'off'
    if member in ('beam', 'method'):
      return value
    return liqref_sequence.text(value)

  def _sequence_cell_changed(self, item):
    '''
    A cell of the sequence's table changed (K7, B7): the value read from the cell, ``Model.set_angle``; taken and
    written: the table and K9's fields decided again, the sentence said last, the drawing asked for; taken and equal:
    the row filled again; refused: the row filled again and the refusal said, no dialog.
    '''
    position=item.row()+1
    _header, member, index=SEQUENCE_COLUMNS[item.column()]
    angles=self.liqref.angles()
    if member is None or position>len(angles):
      self._table_mode()
      return
    before=angles[position-1]
    try:
      if member in ('beam', 'method'):
        value=item.text().strip()
      elif member=='subtract':
        value=item.checkState()==QtCore.Qt.Checked
      else:
        value=liqref_sequence.typed(item.text())
        if member in ('peak', 'tof', 'background'):
          held=list(getattr(before, member) or (None,)*(4 if member=='background' else 2))
          held[index]=value
          value=tuple(held)
      after=self.liqref.set_angle(position, member, value)
    except LiqrefError as error:
      self._refill_sequence_row(position)
      self._say_liqref(u'LIQREF: position %d is not changed: %s'%(position, error))
      return
    if getattr(after, member)==getattr(before, member) and after.run==before.run:
      self._refill_sequence_row(position)
      return
    self._band_mode()
    self._say_change(u'LIQREF position %d of %d (run %s): %s %s -> %s.'%(
        position, len(self.liqref.angles()), self._member_text('run', after.run), SEQUENCE_WORDS[member],
        self._member_text(member, getattr(before, member)), self._member_text(member, getattr(after, member))))
    self.trigger('initiateReflectivityPlot', False)

  def _refill_sequence_row(self, position):
    old=self.auto_change_active
    self.auto_change_active=True
    try:
      self._fill_sequence_row(self.liqref.angles()[position-1])
    finally:
      self.auto_change_active=old

  def _add_angle(self, run):
    '''"Keep Item in List" for a LIQREF run with a sequence open: the run added as the last angle (K7, B8).'''
    try:
      position, own, copied=self.liqref.add_run(run)
    except LiqrefError as error:
      self._say_liqref(u'LIQREF: run %s is not added: %s'%(run, error))
      return
    self._band_mode()
    parts=[]
    if own:
      parts.append(u'%s as the sequence held them for that position'%u', '.join(own))
    if copied:
      parts.append(u"%s as position %d's"%(u', '.join(copied), position-1))
    sentence=u'LIQREF run %s added as position %d of %d'%(run, position, position)
    self._say_change(sentence+(u': '+u'; '.join(parts) if parts else u'')+u'.')
    self.trigger('initiateReflectivityPlot', False)

  def _selected_angle(self):
    row=self.ui.reductionTable.currentRow()
    if row<0:
      self._say_liqref(u'LIQREF: no angle is selected in the table.')
      return None
    return row+1

  def _remove_angle(self):
    '''"Remove" for the sequence's table: the current row's angle taken out (K7, B8).'''
    position=self._selected_angle()
    if position is None:
      return
    try:
      run=self.liqref.remove_position(position)
    except LiqrefError as error:
      self._say_liqref(u'LIQREF: position %d is not removed: %s'%(position, error))
      return
    table=self.ui.reductionTable
    column=max(table.currentColumn(), 0)
    self._band_mode()
    count=len(self.liqref.angles())
    table.setCurrentCell(min(position-1, count-1), column)
    self._say_change(u'LIQREF position %d (run %s) removed: %d %s.'%(
        position, self._member_text('run', run), count, u'angle remains' if count==1 else u'angles remain'))
    self.trigger('initiateReflectivityPlot', False)

  def _move_angle(self, step):
    '''"Move Angle Up" (step -1) and "Move Angle Down" (step 1): the current row's angle moved, the current cell
    going with it (K7, B8).'''
    position=self._selected_angle()
    if position is None:
      return
    try:
      self.liqref.move_position(position, position+step)
    except LiqrefError as error:
      self._say_liqref(u'LIQREF: position %d is not moved: %s'%(position, error))
      return
    table=self.ui.reductionTable
    column=max(table.currentColumn(), 0)
    self._band_mode()
    table.setCurrentCell(position+step-1, column)
    angles=self.liqref.angles()
    self._say_change(u'LIQREF run %s moved from position %d to position %d of %d.'%(
        self._member_text('run', angles[position+step-1].run), position, position+step, len(angles)))
    self.trigger('initiateReflectivityPlot', False)

  def _band_values(self):
    ui=self.ui
    return tuple(field.value() for field in (ui.refXPos, ui.refXWidth, ui.refYPos, ui.refYWidth, ui.bgCenter,
                                            ui.bgWidth))+(ui.bgActive.isChecked(),)

  def _show_bands(self, shown):
    '''
    A run's bands in sequence mode (K9, B6): the fields hold the peak's and the low-resolution range's centre and width,
    the checkbox the subtraction, each under ``auto_change_active``; the four fields take a typed value when it is
    entered; a member that is not taken has its fields disabled, holding what they held; the background's two fields
    are disabled, their tooltip giving its bounds; and the lines (B10).
    '''
    ui=self.ui
    peak, low=shown.peak, shown.low_resolution
    four=liqref_bands.bounds(shown.background, peak)
    old=self.auto_change_active
    self.auto_change_active=True
    try:
      for field in (ui.refXPos, ui.refXWidth, ui.refYPos, ui.refYWidth):
        field.setKeyboardTracking(False)
      if peak is not None:
        center, width=liqref_bands.fields(*peak)
        ui.refXPos.setValue(center)
        ui.refXWidth.setValue(width)
      if low is not None:
        center, width=liqref_bands.fields(*low)
        ui.refYPos.setValue(center)
        ui.refYWidth.setValue(width)
      if shown.subtract is not None:
        ui.bgActive.setChecked(shown.subtract)
      for field in (ui.refXPos, ui.refXWidth):
        field.setEnabled(peak is not None)
      for field in (ui.refYPos, ui.refYWidth):
        field.setEnabled(low is not None)
      ui.bgActive.setEnabled(shown.subtract is not None)
      if four is not None:
        tip=u"LIQREF's background is two bands: %d to %d and %d to %d. Drag a bound on the projection."%four
      else:
        tip=u"LIQREF's background is not shown for this run."
      for field in (ui.bgCenter, ui.bgWidth):
        field.setEnabled(False)
        field.setToolTip(tip)
    finally:
      self.auto_change_active=old
    self._shown_bands=shown
    self._draw_band_lines(draw=True)

  def _leave_band_mode(self):
    '''
    Window mode (K9, B6), acting only where the mode was the sequence's: the four fields track the keyboard again, the
    six fields and the checkbox are enabled, the two tooltips are the form's own and the window's own values are put
    back; the lines that only sequence mode draws are not visible.
    '''
    if self._band_run is None:
      # the window's own mode already: nothing to leave, nothing changed and nothing drawn (K9 v2, B6)
      return
    ui=self.ui
    for field in (ui.refXPos, ui.refXWidth, ui.refYPos, ui.refYWidth):
      field.setKeyboardTracking(True)
    for field in (ui.refXPos, ui.refXWidth, ui.refYPos, ui.refYWidth, ui.bgCenter, ui.bgWidth, ui.bgActive):
      field.setEnabled(True)
    ui.bgCenter.setToolTip(self._form_tips[0])
    ui.bgWidth.setToolTip(self._form_tips[1])
    old=self.auto_change_active
    self.auto_change_active=True
    try:
      for field, value in zip((ui.refXPos, ui.refXWidth, ui.refYPos, ui.refYWidth, ui.bgCenter, ui.bgWidth),
                              self._own_band_values):
        field.setValue(value)
      ui.bgActive.setChecked(self._own_band_values[6])
    finally:
      self.auto_change_active=old
    self._band_run, self._shown_bands, self._band_drag=None, None, None
    self._draw_band_lines(draw=True)

  def _say_bands(self, run):
    '''The sentence of a run's bands, at INFO (K9, B9).'''
    self._say_liqref(liqref_bands.said(run, self.liqref.position(run), len(self.liqref.recipe.runs),
                                       self.liqref.bands(run)))

  def _band_field_changed(self):
    '''
    A field changed in sequence mode (K9, B7): the peak's and the low-resolution range's ends taken from the fields in
    whole pixels, the subtraction from the checkbox (a member not taken is not read); the fields written again with
    what is taken; the lines moved; then, unless a band is being dragged (B8), the model changed with the members that
    differ and the drawing asked for.
    '''
    ui=self.ui
    shown=self._shown_bands
    if shown.peak is not None:
      shown=shown._replace(peak=liqref_bands.ends(ui.refXPos.value(), ui.refXWidth.value(),
                                                  liqref_bands.RESOLVED-1))
    if shown.low_resolution is not None:
      shown=shown._replace(low_resolution=liqref_bands.ends(ui.refYPos.value(), ui.refYWidth.value(),
                                                            liqref_bands.ACROSS-1))
    if shown.subtract is not None:
      shown=shown._replace(subtract=ui.bgActive.isChecked())
    old=self.auto_change_active
    self.auto_change_active=True
    try:
      if shown.peak is not None:
        center, width=liqref_bands.fields(*shown.peak)
        ui.refXPos.setValue(center)
        ui.refXWidth.setValue(width)
      if shown.low_resolution is not None:
        center, width=liqref_bands.fields(*shown.low_resolution)
        ui.refYPos.setValue(center)
        ui.refYWidth.setValue(width)
    finally:
      self.auto_change_active=old
    self._shown_bands=shown
    self._draw_band_lines(draw=True)
    if self._band_drag is None and self._commit_bands() is not None:
      self.trigger('initiateReflectivityPlot', False)

  def _commit_bands(self):
    '''
    One ``Model.set_bands`` with the shown members that differ from the model's, and the sentence of B9 where it wrote
    (K9, B7, B8). Returns whether it wrote; None where the model refused: its error is said at INFO, no dialog, and the
    mode is decided again.
    '''
    run, shown=self._band_run, self._shown_bands
    now=self.liqref.bands(run)
    changes={}
    for name in ('peak', 'background', 'subtract', 'low_resolution'):
      value=getattr(shown, name)
      if value is not None and (now is None or value!=getattr(now, name)):
        changes[name]=value
    if not changes:
      return False
    try:
      self.liqref.set_bands(run, **changes)
    except LiqrefError as error:
      self._say_liqref(u'LIQREF: the bands are not changed: %s'%error)
      self._band_mode()
      return None
    self._table_mode()
    self._say_change(liqref_bands.said(run, self.liqref.position(run), len(self.liqref.recipe.runs),
                                       self.liqref.bands(run)))
    return True

  def _band_pick(self, event, place):
    '''
    A press, or a motion with a button held, on x_project or xtof_overview in sequence mode (K9, B8): a press takes, by
    the left button, the nearest of the peak's centre and the background's bounds that are not 0 (at equal distance the
    centre, then the bounds in the entry's order), by the right one the peak's width; what is taken is held until the
    release. The centre and the width move through the fields (B7 takes them); a held bound follows the mouse in whole
    pixels, never 0. A member that is not taken is not moved.
    '''
    shown=self._shown_bands
    if self._band_drag is None:
      held=None
      if event.button==1:
        candidates=[]
        if shown.peak is not None:
          candidates.append(('centre', (shown.peak[0]+shown.peak[1])/2.))
        if shown.background is not None:
          candidates+=[(('bound', index), value) for index, value in enumerate(shown.background) if value!=0]
        if candidates:
          held=min(candidates, key=lambda candidate: abs(place-candidate[1]))[0]
      elif event.button==3 and shown.peak is not None:
        held='width'
      if held is None:
        return
      self._band_drag=held
    held=self._band_drag
    if held=='centre':
      self.ui.refXPos.setValue(place)
    elif held=='width':
      self.ui.refXWidth.setValue(abs(self.ui.refXPos.value()-place)*2.)
    elif isinstance(held, tuple):
      background=list(shown.background)
      background[held[1]]=liqref_bands.bound(place, liqref_bands.RESOLVED-1)
      self._shown_bands=shown._replace(background=tuple(background))
      self._draw_band_lines(draw=True)

  def _band_extra_lines(self, make):
    '''
    The two lines more that sequence mode draws for the background's bounds on x_project and on xtof_overview, of the
    colour of the base's background lines there (K9, B10); made, where ``make``, on the plots as they now are.
    '''
    for name, plot, vertical, base in (('x_project', self.ui.x_project, True, self.proj_lines),
                                       ('xtof_overview', self.ui.xtof_overview, False, self.overview_lines)):
      ax=plot.canvas.ax
      lines=[line for line in self._band_extra.get(name, []) if line.axes is ax and line in ax.get_lines()]
      if len(lines)!=2:
        lines=[]
        if make and base:
          draw=ax.axvline if vertical else ax.axhline
          lines=[draw(0., color='black', visible=False) for _ in range(2)]
      self._band_extra[name]=lines
    return self._band_extra

  @staticmethod
  def _place(line, value, vertical):
    '''A band line at ``value`` (vertical: on x), or not visible where ``value`` is None (K9, B10).'''
    if value is None:
      line.set_visible(False)
      return
    if vertical:
      line.set_xdata([value, value])
    else:
      line.set_ydata([value, value])
    line.set_visible(True)

  def _draw_band_lines(self, draw=False):
    '''
    The band lines (K9, B10). In sequence mode every band line stands at a number of the shown bands and none at a value
    of bgCenter or bgWidth, and a member that is not taken has no visible line: on x_project the peak's centre and ends
    and the background's four bounds (its two lines and two more), on y_project the low-resolution range's ends, on
    xy_overview the peak's ends and the range's, on xtof_overview the peak's ends and the four bounds. In window mode
    the base's lines stand as the base puts them, visible, and the two lines more are not visible.
    '''
    shown=self._shown_bands if self._band_run is not None else None
    extra=self._band_extra_lines(make=shown is not None)
    projections=list(self.proj_lines) if self.proj_lines is not None else []
    overview=list(self.overview_lines) if self.overview_lines else []
    if shown is None:
      for line in projections+overview:
        line.set_visible(True)
      for line in extra['x_project']+extra['xtof_overview']:
        line.set_visible(False)
    else:
      peak, low=shown.peak, shown.low_resolution
      four=liqref_bands.bounds(shown.background, peak) or (None, None, None, None)
      lo, hi=peak if peak is not None else (None, None)
      centre=None if peak is None else (lo+hi)/2.
      x0, x1=low if low is not None else (None, None)
      if projections:
        for line, value in zip(projections[:5]+extra['x_project'], (lo, centre, hi)+tuple(four)):
          self._place(line, value, True)
        self._place(projections[5], x0, True)
        self._place(projections[6], x1, True)
      if len(overview)==8:
        for line, value, vertical in zip(overview[:4], (lo, hi, x0, x1), (True, True, False, False)):
          self._place(line, value, vertical)
      if len(overview)>=4:
        for line, value in zip(overview[-4:]+extra['xtof_overview'], (lo, hi)+tuple(four)):
          self._place(line, value, False)
    if draw:
      if projections:
        self.ui.x_project.draw()
        self.ui.y_project.draw()
      if overview:
        self.ui.xy_overview.draw()
        self.ui.xtof_overview.draw()

  @log_call
  def calc_refl(self):
    if self.active_data is None:
      return False
    data=self.active_data[self.active_channel]
    if results.is_liqref(data):
      # the model's curve for the run; nothing of the old engine's numbers (no angle, no counts in the region)
      if self.background_dialog:
        # the advanced background has nothing to show for a LIQREF run, and its drawing reads the old engine's
        # result: closed, and its own closing takes its drawings off the window's signals (K10, B8)
        self.background_dialog.close()
        self._say_liqref(NOT_AVAILABLE['advanced background'])
      if results.model().will_reduce(data.number):
        # this run's sequence will be reduced now: a heavy action, acknowledged at once (K10, B2); a kept result,
        # a kept error and a run the sequence does not hold reduce nothing, and open no scope (v2)
        with self.busy(u'Reducing LIQREF sequence...'):
          self.refl=results.reflectivity(data)
      else:
        self.refl=results.reflectivity(data)
      self.ui.datasetAi.setText(u'-')
      self.ui.datasetROI.setText(u'-')
      self._fill_settings_panel()
      return True
    if self.ui.directPixelOverwrite.value()>=0:
      dpix=self.ui.directPixelOverwrite.value()
    else:
      dpix=None
    if self.ui.trustDANGLE.isChecked():
      try:
        tth=data.dangle-float(self.ui.dangle0Overwrite.text())
      except ValueError:
        tth=None
    else:
      grad_per_pixel=data.det_size_x/data.dist_sam_det/data.xydata.shape[1]*180./pi
      tth=data.sangle*2.-(data.dpix-self.ui.refXPos.value())*grad_per_pixel
    bg_poly_regions=None
    # get additional background options from dialog, if it has been opened
    if self.background_dialog:
      bg_tof_constant=self.background_dialog.ui.presumeIofLambda.isChecked()
      if self.background_dialog.ui.polyregionActive.isChecked():
        bg_poly_regions=list(self.background_dialog.polygons)
      bg_scale=self.background_dialog.ui.scaleFactor.value()
    else:
      bg_tof_constant=False
      bg_scale=1.
    if type(self.active_data.number) is list:
      number='['+",".join(map(str, self.active_data.number))+']'
    else:
      number=str(self.active_data.number)
    normalization=self.getNorm()
    options=dict(
                x_pos=self.ui.refXPos.value(),
                x_width=self.ui.refXWidth.value(),
                y_pos=self.ui.refYPos.value(),
                y_width=self.ui.refYWidth.value(),
                bg_pos=self.ui.bgCenter.value(),
                bg_width=self.ui.bgWidth.value(),
                scale=10**self.ui.refScale.value(),
                extract_fan=self.ui.fanReflectivity.isChecked(),
                P0=self.ui.rangeStart.value(),
                PN=self.ui.rangeEnd.value(),
                number=number,
                tth=tth,
                dpix=dpix,
                bg_tof_constant=bg_tof_constant,
                bg_poly_regions=bg_poly_regions,
                # scale background by 0. if BG box not checked
                bg_scale_factor=(bg_scale*self.ui.bgActive.isChecked()),
                # BG-X (subtract_background) is the v2-faithful background flag,
                # driven by the background checkbox; off-spec flux floor masks
                # unilluminated DB-flux TOF bins.
                subtract_background=self.ui.bgActive.isChecked(),
                offspec_flux_floor=10**self._offspecFluxFloor.value(),
                normalization=normalization,
                  )

    self.refl=results.reflectivity(data, **options)
    self.ui.datasetAi.setText(u"%.3f°"%(self.refl.ai*180./pi))
    self.ui.datasetROI.setText(u"%.4g"%(self.refl.Iraw.sum()))
    if normalization is not None:
      if self.ui.fanReflectivity.isChecked():
        self.cut_areas['fan']=(self.ui.rangeStart.value(), self.ui.rangeEnd.value())
      else:
        self.cut_areas[normalization]=(self.ui.rangeStart.value(), self.ui.rangeEnd.value())
    return True

  @log_call
  def plot_refl(self, preserve_lim=False):
    '''
    Calculate and display the reflectivity from the current dataset
    and any dataset stored. Intensities from direct beam
    measurements can be used for normalization.
    '''
    if not self.calc_refl():
      return
    options=self.refl.options
    liqref=isinstance(self.refl, LiqrefReflectivity)
    if liqref:
      # the library trims the curve by its own settings: drawn whole, through the normalized branch
      P0=len(self.refl.Q)
      PN=0
      if self.refl.said:
        self._say_liqref(self.refl.said)
    else:
      P0=len(self.refl.Q)-self.ui.rangeStart.value()
      PN=self.ui.rangeEnd.value()

    if len(self.ui.refl.toolbar._nav_stack)>0:
      nav_state=self.ui.refl.toolbar._nav_stack()
    else:
      nav_state=None

    self.ui.refl.clear()
    if not liqref and self.active_data[self.active_channel].total_counts==0:
      self.ui.refl.canvas.ax.text(0.5, 0.5,
                                  u'No points to show\nin active dataset!',
                                  horizontalalignment='center',
                                  verticalalignment='center',
                                  fontsize=14,
                                  transform=self.ui.refl.canvas.ax.transAxes)

    elif liqref and len(self.refl.Q)>0:
      # a LIQREF sequence (K10, B4 to B6), each curve whole, in this order, the later over the earlier: the opened
      # file's curve, the sequence's other angles, the combined curve, the active run's, and the marks of the points
      # whose error exceeds their value; x logarithmic as in the library's own figure
      model=results.model()
      active=self.refl.options['number']
      curves=model.curves()
      opened=model.opened_curve
      if opened is not None:
        self.ui.refl.errorbar(opened.Q, opened.R, yerr=opened.dR, label=u'opened file', color='#999999')
      others=[curve for curve in curves if curve.options['number']!=active]
      for i, curve in enumerate(others):
        self.ui.refl.errorbar(curve.Q, curve.R, yerr=curve.dR, label=curve.options['number'],
                              color=self._refl_color_list[i%len(self._refl_color_list)])
      combined=model.combined()
      if combined is not None:
        self.ui.refl.plot(combined.Q, combined.R, '-', lw=1, color='darkorange', label=u'combined')
      self.ui.refl.errorbar(self.refl.Q, self.refl.R, yerr=self.refl.dR, label='Active', lw=2, color='black')
      wide=[curve.dR>curve.R for curve in curves]
      count=sum(int(mask.sum()) for mask in wide)
      if count:
        # the points a logarithmic axis can show are marked; the count is of all, those it cannot show among them
        shown=[mask&(curve.R>0) for mask, curve in zip(wide, curves)]
        self.ui.refl.plot([q for mask, curve in zip(shown, curves) for q in curve.Q[mask]],
                          [r for mask, curve in zip(shown, curves) for r in curve.R[mask]], 'x', linestyle='none',
                          color='magenta', label=u'error larger than value: %i points'%count)
      self.ui.refl.set_ylabel(u'I')
      self.ui.refl.set_xlabel(u'Q$_z$ [Å$^{-1}$]')
      self.ui.refl.set_xscale('log')

    elif options['normalization']:
      ymin=1e50
      ymax=1e-50
      ynormed=self.refl.R[PN:P0]
      if len(ynormed[ynormed>0])>=2:
        ymin=min(ymin, ynormed[ynormed>0].min())
        ymax=max(ymax, ynormed.max())
        self.ui.refl.errorbar(self.refl.Q[PN:P0], ynormed,
                              yerr=self.refl.dR[PN:P0], label='Active', lw=2, color='black')
      else:
        self.ui.refl.canvas.ax.text(0.5, 0.5,
                                    u'No points to show\nin active dataset!',
                                    horizontalalignment='center',
                                    verticalalignment='center',
                                    fontsize=14,
                                    transform=self.ui.refl.canvas.ax.transAxes)
      for i, refli in enumerate(self.reduction_list):
        #self.ui.refl.semilogy(x, y/self.ref_norm, label=str(settings['index']))
        P0i=len(refli.Q)-refli.options['P0']
        PNi=refli.options['PN']
        ynormed=refli.R[PNi:P0i]
        try:
          ymin=min(ymin, ynormed[ynormed>0].min())
        except ValueError:
          pass
        try:
          ymax=max(ymax, ynormed.max())
        except ValueError:
          pass
        self.ui.refl.errorbar(refli.Q[PNi:P0i], ynormed,
                              yerr=refli.dR[PNi:P0i], label=str(refli.options['number']),
                              color=self._refl_color_list[i%len(self._refl_color_list)])
      self.ui.refl.set_ylabel(u'I')
      self.ui.refl.canvas.ax.set_ylim((ymin*0.9, ymax*1.1))
      self.ui.refl.set_xlabel(u'Q$_z$ [Å$^{-1}$]')
    else:
      try:
        ymin=min(self.refl.BG[self.refl.BG>0].min(), self.refl.I[self.refl.I>0].min())
      except ValueError:
        try:
          ymin=self.refl.I[self.refl.I>0].min()
        except ValueError:
          ymin=1e-10
      ymax=max(self.refl.BG.max(), self.refl.I.max())
      self.ui.refl.errorbar(self.refl.lamda, self.refl.I, yerr=self.refl.dI, label='I-'+options['number'])
      self.ui.refl.errorbar(self.refl.lamda, self.refl.BG, yerr=self.refl.dBG, label='BG-'+options['number'])
      self.ui.refl.set_ylabel(u'I')
      self.ui.refl.canvas.ax.set_ylim((ymin*0.9, ymax*1.1))
      self.ui.refl.set_xlabel(u'$\\lambda{}$ [Å]')
    if self.ui.logarithmic_y.isChecked():
      self.ui.refl.set_yscale('log')
    else:
      self.ui.refl.set_yscale('linear')
    if not liqref or self.ui.refl.canvas.ax.get_legend_handles_labels()[0]:
      # a LIQREF result without points, alone on the plot, has nothing to put in a legend
      self.ui.refl.legend()
    if nav_state is not None:
      self.ui.refl.toolbar.push_current()
      self.ui.refl.toolbar._nav_stack.push(nav_state)
    if preserve_lim:
      # reset the last zoom position
      self.ui.refl.toolbar._update_view()
    else:
      self.ui.refl.toolbar._nav_stack._pos=0
    self.ui.refl.draw()
    self.ui.refl.toolbar.set_history_buttons()

  @log_call
  def _replotOffspec(self, *_):
    '''Re-render the off-spec preview if data is loaded (no-op on empty state).
    Wrapped in ``self.busy`` so the statusbar message + wait cursor fire
    immediately -- the off-spec preview iterates every reduction-list file and
    re-runs OffSpecular per channel, so a single replot can take many seconds.
    Without the wrap the user just sees the GUI freeze (see prompt-35-todo §N4).'''
    if getattr(self, 'active_data', None) is None or not getattr(self, 'reduction_list', None):
      return
    with self.busy(u'Off-specular preview...'):
      self.plot_offspec()

  def _on_offspec_intensity_user_set(self, *_):
    '''Mark the off-spec intensity bounds as user-controlled when the
    user edits ``offspecImin`` or ``offspecImax``.  Gated by
    ``auto_change_active`` so a programmatic setValue inside
    ``plot_offspec`` (the auto-fit pass) does not flip the flag.
    '''
    if self.auto_change_active:
      return
    self._offspec_auto_fit_pending=False

  def _offspec_intensity_extent(self, prepared):
    '''Return (Imin, Imax) covering the positive-S values in the
    visible (PN:P0) slice of every prepared OffSpecular, or (None, None)
    if no positive value exists.  Used by ``plot_offspec``'s auto-fit
    pass.  Imax is the actual max; Imin is the 1st-percentile positive
    value floored at 1e-8 so a single outlier-low pixel does not stretch
    the log scale.
    '''
    from numpy import concatenate, percentile
    parts=[]
    for _ch_i, offspec, P0, PN in prepared:
      sub=offspec.S[:, PN:P0]
      pos=sub[sub > 0]
      if pos.size:
        parts.append(pos.ravel())
    if not parts:
      return None, None
    all_pos=concatenate(parts)
    I_max=float(all_pos.max())
    # 1st-percentile floor so a single near-zero pixel does not push
    # Imin down by orders of magnitude on the log scale.
    I_min=float(max(percentile(all_pos, 1.0), 1e-8))
    if I_min >= I_max:
      return None, None
    return I_min, I_max

  def plot_offspec(self):
    '''
    Create an offspecular plot for all channels of the datasets in the
    reduction list. The user can define upper and lower bounds for the
    plotted intensity and select the coordinates to be ither kiz-kfz vs. Qz,
    Qx vs. Qz or kiz vs. kfz.

    If ``_offspec_auto_fit_pending`` is True (set by ``clearRefList`` and
    by the first add to an empty reduction list), the intensity bounds
    spinboxes are auto-fit to the actual data extent on this pass and the
    flag is cleared.  A subsequent user edit of either bound disables
    further auto-fit until the reduction list is reset.
    '''
    plots=[self.ui.offspec_pp, self.ui.offspec_mm,
           self.ui.offspec_pm, self.ui.offspec_mp]
    for plot in plots:
        plot.clear()
    for i in range(len(self.active_data), 4):
      if plots[i].cplot is not None:
        plots[i].draw()
    # Pre-pass: compute OffSpecular for every (item, channel) pair and stash
    # the slices we will pcolormesh.  Pulling the OffSpec construction out of
    # the inner draw loop lets us auto-fit the intensity bounds from real
    # data before the pcolormesh LogNorm is built, without paying the
    # extraction cost twice (NXSData hits the cache on the second loop).
    Qzmax=0.01
    prepared=[]   # list of (channel_idx, OffSpecular, P0, PN)
    for item in self.reduction_list:
      if type(item.origin) is list:
        flist=[origin[0] for origin in item.origin]
        data_all=NXSMultiData(flist, **item.read_options)
      else:
        fname=item.origin[0]
        data_all=NXSData(fname, **item.read_options)
      for i, channel in enumerate(self.ref_list_channels):
        selected_data=data_all[channel]
        # Apply the live off-spec BG-X / flux-floor controls so the preview
        # responds immediately (export bakes these at reduce time, see calcReflParams).
        opts=dict(item.options)
        opts['subtract_background']=self.ui.bgActive.isChecked()
        opts['offspec_flux_floor']=10**self._offspecFluxFloor.value()
        offspec=OffSpecular(selected_data, **opts)
        P0=len(selected_data.tof)-item.options['P0']
        PN=item.options['PN']
        Qzmax=max(offspec.Qz[int(item.options['x_pos']), PN:P0].max(), Qzmax)
        prepared.append((i, offspec, P0, PN))
    # Auto-fit pass: if pending, set the spinboxes from the SLICES we will
    # actually plot (so Imin reflects the smallest positive S in the visible
    # region, Imax the brightest).  auto_change_active gates the
    # `_on_offspec_intensity_user_set` slot so the setValue does not flip
    # the pending flag back off.
    if self._offspec_auto_fit_pending and prepared:
      I_min_data, I_max_data=self._offspec_intensity_extent(prepared)
      if I_min_data is not None and I_max_data is not None:
        self.auto_change_active=True
        try:
          self.ui.offspecImin.setValue(log10(I_min_data))
          self.ui.offspecImax.setValue(log10(I_max_data))
        finally:
          self.auto_change_active=False
        self._offspec_auto_fit_pending=False
    Imin=10**self.ui.offspecImin.value()
    Imax=10**self.ui.offspecImax.value()
    # Draw pass: pcolormesh each prepared slice.
    for ch_i, offspec, P0, PN in prepared:
      plot=plots[ch_i]
      ki_z, kf_z, Qx, Qz, S=offspec.ki_z, offspec.kf_z, offspec.Qx, offspec.Qz, offspec.S
      if self.ui.kizmkfzVSqz.isChecked():
        plot.pcolormesh((ki_z-kf_z)[:, PN:P0],
                                      Qz[:, PN:P0], S[:, PN:P0], log=True,
                                      imin=Imin, imax=Imax, cmap=self.color,
                                      shading='gouraud')
      elif self.ui.qxVSqz.isChecked():
        plot.pcolormesh(Qx[:, PN:P0],
                                      Qz[:, PN:P0], S[:, PN:P0], log=True,
                                      imin=Imin, imax=Imax, cmap=self.color,
                                      shading='gouraud')
      else:
        plot.pcolormesh(ki_z[:, PN:P0],
                                      kf_z[:, PN:P0], S[:, PN:P0], log=True,
                                      imin=Imin, imax=Imax, cmap=self.color,
                                      shading='gouraud')
    for i, channel in enumerate(self.ref_list_channels):
      plot=plots[i]
      if self.ui.kizmkfzVSqz.isChecked():
        plot.canvas.ax.set_xlim([-0.03, 0.03])
        plot.canvas.ax.set_ylim([0., Qzmax])
        plot.set_xlabel(u'k$_{i,z}$-k$_{f,z}$ [Å$^{-1}$]')
        plot.set_ylabel(u'Q$_z$ [Å$^{-1}$]')
      elif self.ui.qxVSqz.isChecked():
        plot.canvas.ax.set_xlim([-0.001, 0.001])
        plot.canvas.ax.set_ylim([0., Qzmax])
        plot.set_xlabel(u'Q$_x$ [Å$^{-1}$]')
        plot.set_ylabel(u'Q$_z$ [Å$^{-1}$]')
      else:
        plot.canvas.ax.set_xlim([0., Qzmax/2.])
        plot.canvas.ax.set_ylim([0., Qzmax/2.])
        plot.set_xlabel(u'k$_{i,z}$ [Å$^{-1}$]')
        plot.set_ylabel(u'k$_{f,z}$ [Å$^{-1}$]')
      plot.set_title(channel)
      if plot.cplot is not None:
        plot.cplot.set_clim([Imin, Imax])
        if self.ui.show_colorbars.isChecked() and plots[i].cbar is None:
          plots[i].cbar=plots[i].canvas.fig.colorbar(plots[i].cplot)
      plot.draw()

  @log_call
  def change_offspec_colorscale(self):
    plots=[self.ui.offspec_pp, self.ui.offspec_mm,
           self.ui.offspec_pm, self.ui.offspec_mp]
    Imin=10**self.ui.offspecImin.value()
    Imax=10**self.ui.offspecImax.value()
    if Imin>=Imax:
      return
    self._activity_transient(u'Adjusting off-specular color scale...')
    for i, ignore in enumerate(self.ref_list_channels):
      plot=plots[i]
      if plot.cplot is not None:
        for item in plot.canvas.ax.collections:
          item.set_clim(Imin, Imax)
      plot.draw()

  @log_call
  def clip_offspec_colorscale(self):
    with self.busy(u'Clipping off-specular color scale...'):
      plots=[self.ui.offspec_pp, self.ui.offspec_mm,
             self.ui.offspec_pm, self.ui.offspec_mp]
      Imin=1e10
      for i, ignore in enumerate(self.ref_list_channels):
        plot=plots[i]
        if plot.cplot is not None:
          for item in plot.canvas.ax.collections:
            I=item.get_array()  # noqa: E741
            Imin=min(Imin, I[I>0].min())
      for i, ignore in enumerate(self.ref_list_channels):
        plot=plots[i]
        if plot.cplot is not None:
          for item in plot.canvas.ax.collections:
            I=item.get_array()  # noqa: E741
            I[I<=0]=Imin
            item.set_array(I)
        plot.draw()

  @log_call
  def change_gisans_colorscale(self):
    plots=[self.ui.gisans_pp, self.ui.gisans_mm,
           self.ui.gisans_pm, self.ui.gisans_mp]
    Imin=10**self.ui.gisansImin.value()
    Imax=10**self.ui.gisansImax.value()
    if Imin>=Imax:
      return
    self._activity_transient(u'Adjusting GISANS color scale...')
    for i, ignore in enumerate(self.ref_list_channels):
      plot=plots[i]
      if plot.cplot is not None:
        plot.cplot.set_clim(Imin, Imax)
      plot.draw()

  @log_call
  def plot_gisans(self):
    '''
    Create GISANS plots of the current dataset with Qy-Qz maps.
    '''
    plots=[self.ui.gisans_pp, self.ui.gisans_mm, self.ui.gisans_pm, self.ui.gisans_mp]
    norm=self.getNorm()
    if self._not_for_liqref('GISANS', dataset_only=True) or norm is None:
      for plot in plots:
        plot.clear()
        plot.draw()
      return
    if isinstance(self.refl, LiqrefReflectivity):
      # a file just opened, its result not made yet: the one on screen is the last file's, a LIQREF result, whose
      # options no GISANS calculation is given
      self.calc_refl()
    for i, plot in enumerate(plots):
      if i>=len(self.active_data):
        if plot.cplot is not None:
          plot.clear()
          plot.draw()
      else:
        plot.clear()
        plot.canvas.fig.text(0.3, 0.5, "Pease wait for calculation\nto be finished.")
        plot.draw()
    info('Calculating GISANS projection...')
    self.activity_indicator.show_busy(u'Calculating GISANS...')
    self.updateEventReadout(0.)

    options=dict(self.refl.options)
    region=where(norm.Rraw>(norm.Rraw.max()*0.1))[0]
    options['P0']=len(norm.Rraw)-region[-1]
    options['PN']=region[0]
    if self._gisansThread:
      self._gisansThread.finished.disconnect()
      self._gisansThread.terminate()
      self._gisansThread.wait(100)
      self._gisansThread=None
    self._gisansThread=gisansCalcThread(self.active_data, options)
    self._gisansThread.updateProgress.connect(self.updateEventReadout)
    self._gisansThread.finished.connect(self._plot_gisans)
    self._gisansThread.start()

  @log_call
  def _plot_gisans(self):
    gisans=self._gisansThread.gisans
    self._gisansThread=None
    info('Calculating GISANS projection, Done.')
    # The thread is done; the remaining pcolormesh draws run on the GUI thread.
    with self.busy(u'Rendering GISANS...'):
      plots=[self.ui.gisans_pp, self.ui.gisans_mm, self.ui.gisans_pm, self.ui.gisans_mp]
      Imin=10**self.ui.gisansImin.value()
      Imax=10**self.ui.gisansImax.value()

      if len(gisans)>1:
        self.ui.frame_gisans_mm.show()
        if len(gisans)==4:
          self.ui.frame_gisans_sf.show()
        else:
          self.ui.frame_gisans_sf.hide()
      else:
        self.ui.frame_xy_mm.hide()
        self.ui.frame_xy_sf.hide()

      for i, datai in enumerate(gisans):
        plots[i].clear_fig()
        plots[i].pcolormesh(datai.QyGrid, datai.QzGrid, datai.SGrid,
                            log=self.ui.logarithmic_colorscale.isChecked(), imin=Imin, imax=Imax,
                            cmap=self.color)
        plots[i].set_xlabel(u'Q$_y$ [Å$^{-1}$]')
        plots[i].set_ylabel(u'Q$_z$ [Å$^{-1}$]')
        plots[i].set_title(self.channels[i])
        if plots[i].cplot is not None:
          plots[i].cplot.set_clim([Imin, Imax])
        if plots[i].cplot is not None and self.ui.show_colorbars.isChecked() and plots[i].cbar is None:
          plots[i].cbar=plots[i].canvas.fig.colorbar(plots[i].cplot)
        plots[i].draw()

  @log_call
  def update_daslog(self):
    '''
    Write parameters from all file daslogs to the tables in the
    daslog tab.
    '''
    table=self.ui.daslogTableBox
    table.setRowCount(0)
    table.sortItems(-1)
    table.setColumnCount(len(self.channels)+2)
    table.setHorizontalHeaderLabels(['Name']+self.channels+['Unit'])
    for j, key in enumerate(sorted(self.active_data[0].logs.keys(), key=lambda s: s.lower())):
      table.insertRow(j)
      table.setItem(j, 0, QtWidgets.QTableWidgetItem(key))
      table.setItem(j, len(self.channels)+1,
                    QtWidgets.QTableWidgetItem(self.active_data[0].log_units[key]))
      for i, _channel, data in self.active_data.numitems():
        item=QtWidgets.QTableWidgetItem(_format_log_value(data.logs[key]))
        try:
          mn, mx=data.log_minmax[key]
          item.setToolTip(u'MIN: %s   MAX: %s'%(_format_log_value(mn),
                                                _format_log_value(mx)))
        except Exception:
          pass
        table.setItem(j, i+1, item)
    table.resizeColumnsToContents()

###### GUI actions

  @log_call
  def fileOpenDialog(self):
    '''
    Show a dialog to open a new file.
    '''
    if self.ui.histogramActive.isChecked():
      filter_=u'Histo Nexus (*histo.nxs);;All (*.*)'
    elif self.ui.oldFormatActive.isChecked():
      filter_=u'Old Nexus (*.nxs);;All (*.*)'
    else:
      filter_=u'Event Nexus (*.nxs.h5);;Legacy Event (*event.nxs);;All (*.*)'
    filenames=QtWidgets.QFileDialog.getOpenFileNames(self, u'Open NXS file...',
                                               directory=self.active_folder,
                                               filter=filter_)[0]
    if filenames:
      filenames=[str(f) for f in filenames]
      if len(filenames)==1:
        self.fileOpen(filenames[0])
      else:
        self.automaticExtraction(filenames)

  @log_call
  def fileOpenSumDialog(self):
    '''
    Show a dialog to open a set of files and sum them together.
    '''
    if self.ui.histogramActive.isChecked():
      filter_=u'Histo Nexus (*histo.nxs);;All (*.*)'
    elif self.ui.oldFormatActive.isChecked():
      filter_=u'Old Nexus (*.nxs);;All (*.*)'
    else:
      filter_=u'Event Nexus (*.nxs.h5);;Legacy Event (*event.nxs);;All (*.*)'
    filenames=QtWidgets.QFileDialog.getOpenFileNames(self, u'Open NXS file...',
                                               directory=self.active_folder,
                                               filter=filter_)[0]
    if filenames:
      filenames=[str(f) for f in filenames]
      self.fileOpenSum(filenames)

  @log_call
  def fileOpenList(self):
    '''
    Called when a new file is selected from the file list.
    '''
    if self.auto_change_active:
      return
    item=self.ui.file_list.currentItem()
    name=str(item.text())
    # only reload if filename was actually changed or file was modified
    self.fileOpen(os.path.join(self.active_folder, name))

  @log_call
  def openByNumber(self, number=None, do_plot=True):
    '''
    Search the data folders for a specific file number and open it.

    Uses _listdir_with_timeout() (thread-isolated) as the primary stall
    protection for sshfs D-state hangs.  SIGALRM (when available) is a
    belt-and-suspenders guard for any residual blocking that escapes the
    thread timeout — e.g. a soft NFS mount returning ETIMEDOUT after a delay.
    '''
    if number is None:
      number=self.ui.numberSearchEntry.text()
    number=str(number).strip()
    if not number:
      return False
    info('Trying to locate file number %s...'%number)
    self.activity_indicator.show_busy(u'Searching for run %s...'%number)
    QtWidgets.QApplication.instance().setOverrideCursor(QtCore.Qt.WaitCursor)
    QtWidgets.QApplication.instance().processEvents()
    # SIGALRM guard: secondary safety net (UNIX only; main thread only).
    # Primary protection is _listdir_with_timeout() inside locate_file().
    _timeout_msg = None
    if hasattr(signal, 'SIGALRM'):
      def _alrm_handler(signum, frame):
        raise TimeoutError('locate_file timed out — is the SNS mount available?')
      _old_handler = signal.signal(signal.SIGALRM, _alrm_handler)
      signal.alarm(40)   # 40 s: longer than _find_file_in_ipts timeout=30
    try:
      found_path=locate_file(int(number),
                              histogram=self.ui.histogramActive.isChecked(),
                              old_format=self.ui.oldFormatActive.isChecked())
    except (ValueError, TypeError):
      found_path=None
    except TimeoutError:
      found_path=None
      _timeout_msg=u'Search timed out — is the SNS mount available?'
    finally:
      if hasattr(signal, 'SIGALRM'):
        signal.alarm(0)
        signal.signal(signal.SIGALRM, _old_handler)
      QtWidgets.QApplication.instance().restoreOverrideCursor()
    if _timeout_msg:
      info(_timeout_msg)
      self.activity_indicator.show_busy(_timeout_msg)
      return False
    if found_path:
      self.ui.numberSearchEntry.setText(u'')
      # fileOpen() opens its own busy scope (message + "Complete" on finish).
      self.fileOpen(os.path.abspath(found_path), do_plot=do_plot)
      return True
    else:
      info('Could not locate %s...'%number)
      self.activity_indicator.show_busy(u'Run %s not found'%number)
      return False

  @log_call
  def nextFile(self):
    item=self.ui.file_list.currentRow()
    if (item+1)<self.ui.file_list.count():
      self.ui.file_list.setCurrentRow(item+1)

  @log_call
  def prevFile(self):
    item=self.ui.file_list.currentRow()
    if item>0:
      self.ui.file_list.setCurrentRow(item-1)

  def _load_liqref_file(self, filename):
    '''
    "Load Extraction" for a file of the new workflow (K11, B5 to B7). False where the reader's own look does not
    take the file (the base's way goes on). Otherwise True: the sequence opened as a whole, its notes said at INFO,
    its first run opened with the window's own fileOpen (K10 reduces and draws), and a summary said through
    _say_liqref where the first run's result has points; or a refusal said once, as a warning, the window as it was.
    '''
    from .liqref.adapter import LiqrefError

    try:
      found=results.model().open_file(filename)
    except LiqrefError as error:
      warning(u'LIQREF: %s is not opened: %s'%(os.path.basename(filename), error))
      return True
    if found is None:
      return False
    opened, raw_file=found
    for note in opened.notes:
      info(note.sentence)
    self.fileOpen(raw_file)
    recipe=opened.recipe
    first=next(run for run in recipe.runs if isinstance(run, int) and not isinstance(run, bool))
    data=None if self.active_data is None else self.active_data[0]
    if results.is_liqref(data) and data.number==first and isinstance(self.refl, LiqrefReflectivity) \
        and len(self.refl.Q)>0:
      summary=u'LIQREF sequence %s of %s opened: %i runs.'%(opened.sequence, recipe.experiment, len(recipe.runs))
      kinds=[]
      for note in opened.notes:
        if note.kind not in kinds:
          kinds.append(note.kind)
      if kinds:
        counted=[(kind, sum(1 for note in opened.notes if note.kind==kind)) for kind in kinds]
        summary+=u' Notes: %s.'%u'; '.join(kind if count==1 else u'%s (%i)'%(kind, count) for kind, count in counted)
      self._say_liqref(summary)
    return True

  @log_call
  def loadExtraction(self, filename=None):
    '''
    Analyse an already extracted dataset header to reload all settings
    used for this extraction for further processing.
    '''
    # QAction.triggered emits a bool (checked state) which arrives here as
    # filename=False when invoked from the menu.  Treat any non-string value
    # the same as None so the file dialog is shown.
    if not isinstance(filename, str):
      filename=None
    if filename is None and self._pending_header is None:
      filename=QtWidgets.QFileDialog.getOpenFileName(self, u'Create extraction from file header...',
                                               directory=paths.results,
                                               filter=u'Extracted Dataset (*.dat)')[0]
    if filename==u'':
      return

    # Announce the action the instant it starts — the header read + multi-file
    # load below can take many seconds, especially over an sshfs mount, and the
    # busy scope guarantees a "Complete" (and cursor restore) on every exit path.
    with self.busy(u'Loading extraction...'):
      if self._pending_header is None and self._load_liqref_file(filename):
        # a file of the new workflow, opened or refused the LIQREF way (K11, B5): MAGREF's lists are not cleared
        return
      self.clearRefList(do_plot=False)
      # Also reset the normalize list so a reload with different read_options
      # (notably a different `bins` / TOF binning) does not retain stale
      # Reflectivity objects bound to the OLD binning.  setNorm() below is
      # called with `do_remove=False` and only adds if the number is NOT
      # already present -- without this clear, the prior session's norms
      # survive and getNorm() returns None on the length mismatch, breaking
      # the xtof_overview normalization.  See `plan/prompt-35-todo.md` T1.
      self.clearNormList()
      if self._pending_header is None:
        with open(filename, 'rb') as _fh:
          text=_fh.read().decode('utf8')
        header=[]
        for line in text.splitlines():
          if not line.startswith('#'):
            break
          header.append(line)
        header='\n'.join(header)
        from_backup=False
      else:
        header=self._pending_header
        self._pending_header=None
        from_backup=True
      try:
        parser=HeaderParser(header, parse_meta=not from_backup,
                            default_bins=self.ui.eventTofBins.value())
      except Exception:
        warning('Could not evaluate header information, probably the wrong format:\n\n',
                exc_info=True)
        return
      # Show a progress dialog so the UI stays responsive during multi-file loading.
      # Without this, the 20-30 s of synchronous I/O makes the window manager
      # mark the application "not responding."
      from .gui_utils import ProgressDialog
      n_files=len(parser.section_data.get('Direct Beam Runs', []))+\
              len(parser.section_data.get('Data Runs', []))
      pb=ProgressDialog(self, title='Loading Extraction',
                        info_start='Loading %i data files...'%n_files,
                        maximum=100)
      pb.show()
      try:
        info('Reloading data from information in file header...')
        parser.parse(callback=pb.progress)
        info('Data loaded')
        if not parser.refls:
          info('No datasets found in header to restore.')
          return
        pb.info.setText('Restoring GUI state...')
        pb.progress(1.0)
        # updating GUI and attributes
        for norm, norm_data in zip(parser.norms, parser.norm_data):
          self.refl=norm
          self.active_data=norm_data
          self.setNorm(do_plot=False, do_remove=False)
        for refl in parser.refls:
          self.refl=refl
          self.addRefList(do_plot=False)
        # update global export options
        if 'Global Options' in parser.section_data:
          export.sampleSize=parser.section_data['Global Options']['sample_length']
        # Seed the spinboxes from the reflectivity-role region (prompt-30).
        # region_db and region_refl were already captured by the setNorm /
        # addRefList calls above, so state restore leaves *both* roles ready:
        # opening a DB next mirrors region_db, opening a refl mirrors
        # region_refl — neither drags the other's stale widths into the wrong
        # role (replaces the old "write the last refl to the UI" seeding).
        self.active_role='refl'
        self._apply_region_to_ui(self.region_refl)
        # load the last file in the list to be in the right directory and trigger plotting
        if type(refl.origin) is list:
          self.fileOpenSum([item[0] for item in refl.origin])
        else:
          self.fileOpen(refl.origin[0])
        self.ref_list_channels=list(self.active_data.keys())
      finally:
        # Dispose via close()+deleteLater(), never destroy(): destroy() tears
        # down the native window but leaves the widget registered, so the
        # QApplication::closeAllWindows() on exit dereferences a dangling
        # QWindow and segfaults (Error 139).
        pb.close()
        pb.deleteLater()

  @log_input
  def cutPoints(self):
    if self._not_for_liqref('cut points'):
      return
    norm=self.getNorm()
    if norm is None:
      return
    region=where(norm.Rraw>=(norm.Rraw.max()*0.05))[0]
    P0=len(norm.Rraw)-region[-1]
    PN=region[0]
    self.ui.rangeStart.setValue(P0)
    self.ui.rangeEnd.setValue(PN)
    info('Changed Cut Points to area with at least 5% of maximum incident intensity')

  @log_input
  def automaticExtraction(self, filenames):
    '''
    Make use of all automatic algorithms to reduce a full set of data in one run.
    Normalization files are detected by the tth angle to the selected peak position.

    The result is shown in the table and can be modified by the user.
    '''
    last_file=''
    stopped=False
    self.clearRefList(do_plot=False)
    for filename in sorted(filenames):
      # read files data and extract reflectivity
      if filename[-4:]=='.nxs':
        self.fileOpen(filename, do_plot=False)
      else:
        if not self.openByNumber(filename, do_plot=False):
          continue
      last_file=filename
      if self._not_for_liqref('automatic extraction', dataset_only=True):
        stopped=True
        break
      self.calc_refl()
      if (self.refl.ai*180./pi)<0.05:
        self.setNorm(do_plot=False, do_remove=False)
      else:
        norm=self.getNorm()
        if norm is None:
          warning('There is a dataset without fitting normalization, automatic extraction stopped!',
               extra={'title': 'Automatic extraction failed'})
          break
        # cut regions where the incident intensity drops below 10% of the maximum
        region=where(norm.Rraw>=(norm.Rraw.max()*0.1))[0]
        P0=len(norm.Rraw)-region[-1]
        PN=region[0]
        self.ui.rangeStart.setValue(P0)
        self.ui.rangeEnd.setValue(PN)
        # normalize total reflection or stich together adjecent scans
        self.normalizeTotalReflection()
        self.addRefList(do_plot=False)
    # rest cut options and show the file, which was added last
    self.ui.rangeStart.setValue(0)
    self.ui.rangeEnd.setValue(0)
    if last_file[-4:]=='.nxs':
      self.fileOpen(last_file, do_plot=True)
    else:
      self.openByNumber(last_file, do_plot=True)
    if stopped:
      # said again after the last open, which clears the status bar: it is what the window shows when this returns
      self._say_liqref(NOT_AVAILABLE['automatic extraction'])

  @log_call
  def autoRef(self):
    '''
    Starting of the active dataset continue to add all subsequent datasets until the incident
    angle get smaller again. Quick method to create a full reflectivity automatically.
    '''
    if self._not_for_liqref('automatic sequence'):
      return
    if self.getNorm() is None:
      warning('Can only use Auto Reflectivity on normalized total reflection dataset')
      return
    with self.busy(u'Building auto reflectivity...'):
      self.clearRefList(do_plot=False)
      self.normalizeTotalReflection()
      self.addRefList(do_plot=False)
      for ignore in range(10):
        last_ai=self.refl.ai
        self.nextFile()
        if self._not_for_liqref('automatic sequence', dataset_only=True):
          # the walk reached a LIQREF file: the sequence ends before it
          break
        if self.refl.ai<(last_ai-0.001):
          break
        self.normalizeTotalReflection()
        self.addRefList(do_plot=False)
      self.stripOverlap()
      self.prevFile()

  @log_call
  def stripOverlap(self):
    '''
    Remove overlapping points in the reflecitviy, cutting always from the lower Qz
    measurements.
    '''
    if self._table_sequence:
      # the table shows a LIQREF sequence: no cell is written (K7, B10)
      self._say_liqref(NOT_AVAILABLE['cut points'])
      return
    if len(self.reduction_list)<2:
      warning('You need to have at least two datasets in the reduction table')
      return
    with self.busy(u'Stripping overlapping points...'):
      for idx, item in enumerate(self.reduction_list[:-1]):
        next_item=self.reduction_list[idx+1]
        end_idx=next_item.Q.shape[0]-next_item.options['P0']
        overlap_idx=where(item.Q>=next_item.Q[end_idx-1])[0][-1]
        self.ui.reductionTable.setItem(idx, 3,
                         QtWidgets.QTableWidgetItem(str(overlap_idx)))

  @log_call
  def onPathChanged(self, base, folder):
    '''
    Update the file list and create a watcher to update the list again if a new file was
    created.
    '''
    self._path_watcher.removePath(self.active_folder)
    self.updateFileList(base, folder)
    self.active_folder=folder
    self._path_watcher.addPath(self.active_folder)

  @log_call
  def folderModified(self, flist=None):
    '''
    Called by the path watcher to update the file list when the folder
    has been modified.
    '''
    # The directory listing (glob) can be slow over sshfs; announce it. Coalesced
    # so a burst of live-data file events doesn't flash repeatedly.
    self._activity_transient(u'Scanning data folder...')
    self.updateFileList(self.active_file, self.active_folder)

  @log_call
  def reloadFile(self):
      self.fileOpen(os.path.join(self.active_folder, self.active_file))

  @log_call
  def updateFileList(self, base, folder):
    '''
    Create a new filelist if the folder has changes.
    '''
    was_active=self.auto_change_active
    self.auto_change_active=True
    if self.ui.histogramActive.isChecked():
      newlist=glob(os.path.join(folder, '*histo.nxs'))
      self.ui.eventModeEntries.hide()
    elif self.ui.oldFormatActive.isChecked():
      newlist=glob(os.path.join(folder, '*.nxs'))
      self.ui.eventModeEntries.hide()
    elif self.ui.eventActive.isChecked():
      self.ui.eventModeEntries.show()
      newlist=sorted(glob(os.path.join(folder, '*.nxs.h5')) +
                     glob(os.path.join(folder, '*event.nxs')))
    else:
      self.ui.histogramActive.setChecked(True)
      return self.updateFileList(base, folder)
    newlist=[os.path.basename(name) for name in newlist]
    oldlist=[self.ui.file_list.item(i).text() for i in range(self.ui.file_list.count())]
    if newlist!=oldlist:
      # only update the list if it has changed
      self.ui.file_list.clear()
      for item in newlist:
        listitem=QtWidgets.QListWidgetItem(item, self.ui.file_list)
        if item==base:
          self.ui.file_list.setCurrentItem(listitem)
    else:
      try:
        self.ui.file_list.setCurrentRow(newlist.index(base))
      except ValueError:
        pass
    self.auto_change_active=was_active

  @log_call
  def updateLabels(self):
    '''
    Write file metadata to the labels in the overview tab.
    '''
    d=self.active_data[self.active_channel]

    try:
      dangle0=u"%.3f° (%.3f°)"%(float(self.ui.dangle0Overwrite.text()), d.dangle0)
    except ValueError:
      dangle0=u"%.3f°"%(d.dangle0)
    if self.ui.directPixelOverwrite.value()>=0:
      dpix=u"%.1f (%.1f)"%(self.ui.directPixelOverwrite.value(), d.dpix)
    else:
      dpix=u"%.1f"%d.dpix
    self.ui.datasetLambda.setText(u"%.2f (%.2f-%.2f) Å"%(self.active_data.lambda_center,
                                                         self.active_data.lambda_center-1.5,
                                                         self.active_data.lambda_center+1.5))
    self.ui.datasetPCharge.setText(u"%.3e"%d.proton_charge)
    self.ui.datasetTime.setText(u"%i s"%d.total_time)
    self.ui.datasetTotCounts.setText(u"%.4e"%d.total_counts)
    try:
      self.ui.datasetRate.setText(u"%.1f cps"%(d.total_counts/d.total_time))
    except ZeroDivisionError:
      self.ui.datasetRate.setText(u"NaN")
    self.ui.datasetDangle.setText(u"%.3f°"%d.dangle)
    self.ui.datasetDangle0.setText(dangle0)
    self.ui.datasetSangle.setText(u"%.3f°"%d.sangle)
    self.ui.datasetDirectPixel.setText(dpix)
    self.ui.currentChannel.setText(
      '<b>%s</b> (%s)&nbsp;&nbsp;&nbsp;Type: %s&nbsp;&nbsp;&nbsp;Current State: <b>%s</b>'%(
        self.active_data.number,
        self.active_data.experiment,
        self.active_data.measurement_type,
        self.active_channel))

  @log_call
  def toggleColorbars(self):
    if not self.auto_change_active:
      with self.busy(u'Updating plot display...'):
        plots=[self.ui.xy_pp, self.ui.xy_mp, self.ui.xy_pm, self.ui.xy_mm,
               self.ui.xtof_pp, self.ui.xtof_mp, self.ui.xtof_pm, self.ui.xtof_mm,
               self.ui.xy_overview, self.ui.xtof_overview,
               self.ui.offspec_pp, self.ui.offspec_mp, self.ui.offspec_pm, self.ui.offspec_mm]
        for plot in plots:
          plot.clear_fig()
        self.overview_lines=None
        self.plotActiveTab()

  @log_call
  def toggleHide(self):
    plots=[self.ui.frame_xy_mm, self.ui.frame_xy_sf, self.ui.frame_xtof_mm, self.ui.frame_xtof_sf,
           self.ui.frame_gisans_pp, self.ui.frame_gisans_mm, self.ui.frame_gisans_sf]
    if self.ui.hide_plots.isChecked():
      for plot in plots:
        plot.do_hide=True
    else:
      for plot in plots:
        plot.show()
        plot.do_hide=False
    self.ui.eventModeEntries.hide()

  @log_call
  def changeRegionValues(self):
    '''
    Called when the reflectivity extraction region has been changed.
    Sets up a trigger to replot the reflectivity with a delay so
    a subsequent change can occur without several replots.
    '''
    if self.auto_change_active:
      return
    if self._band_run is not None:
      # a LIQREF run of the window's sequence: its bands, in whole pixels, into the model (K9, B7)
      self._band_field_changed()
      return
    if self.proj_lines is None:
      return
    # Coalesced status: dragging a region spinbox or toggling BG-X shows
    # "Adjusting..." and settles to "Complete" once changes stop (no per-tick flash).
    self._activity_transient(u'Adjusting extraction region...')
    lines=self.proj_lines
    olines=self.overview_lines

    x_peak=self.ui.refXPos.value()
    x_width=self.ui.refXWidth.value()
    y_pos=self.ui.refYPos.value()
    y_width=self.ui.refYWidth.value()
    bg_pos=self.ui.bgCenter.value()
    bg_width=self.ui.bgWidth.value()

    lines[0].set_xdata([x_peak-x_width/2., x_peak-x_width/2.])
    lines[1].set_xdata([x_peak, x_peak])
    lines[2].set_xdata([x_peak+x_width/2., x_peak+x_width/2.])
    lines[3].set_xdata([bg_pos-bg_width/2., bg_pos-bg_width/2.])
    lines[4].set_xdata([bg_pos+bg_width/2., bg_pos+bg_width/2.])
    lines[5].set_xdata([y_pos-y_width/2., y_pos-y_width/2.])
    lines[6].set_xdata([y_pos+y_width/2., y_pos+y_width/2.])
    self.ui.x_project.draw()
    self.ui.y_project.draw()

    if len(olines)>4:
      olines[0].set_xdata([x_peak-x_width/2., x_peak-x_width/2.])
      olines[1].set_xdata([x_peak+x_width/2., x_peak+x_width/2.])
      olines[2].set_ydata([y_pos-y_width/2., y_pos-y_width/2.])
      olines[3].set_ydata([y_pos+y_width/2., y_pos+y_width/2.])
      self.ui.xy_overview.draw()
    olines[-4].set_ydata([x_peak-x_width/2., x_peak-x_width/2.])
    olines[-3].set_ydata([x_peak+x_width/2., x_peak+x_width/2.])
    olines[-2].set_ydata([bg_pos-bg_width/2., bg_pos-bg_width/2.])
    olines[-1].set_ydata([bg_pos+bg_width/2., bg_pos+bg_width/2.])

    self.ui.xtof_overview.draw()

    if self.ui.fanReflectivity.isChecked() and self.refl and not self.refl.options['extract_fan']:
      old_aca=self.auto_change_active
      self.auto_change_active=False
      self.ui.rangeStart.setValue(self.cut_areas['fan'][0])
      self.ui.rangeEnd.setValue(self.cut_areas['fan'][1])
      self.auto_change_active=old_aca
    elif not self.ui.fanReflectivity.isChecked() and self.refl and self.refl.options['extract_fan']:
      norm=self.getNorm()
      if norm in self.cut_areas:
        old_aca=self.auto_change_active
        self.auto_change_active=False
        self.ui.rangeStart.setValue(self.cut_areas[norm][0])
        self.ui.rangeEnd.setValue(self.cut_areas[norm][1])
        self.auto_change_active=old_aca
    # prompt-30 item 4: snapshot the edited region into the active file's
    # role region so a user edit survives a later switch-away/switch-back.
    # Keyed on the file's *actual* role (not active_role) so a fresh
    # (unclassified) file -- owned by calcReflParams' auto-fit -- cannot
    # pollute either stored role region.
    role=self._active_file_role()
    if role=='db':
      self.region_db=self._read_region_from_ui()
    elif role=='refl':
      self.region_refl=self._read_region_from_ui()
    self.trigger('initiateReflectivityPlot', False)

  @log_call
  def replotProjections(self):
    with self.busy(u'Replotting projections...'):
      self.initiateProjectionPlot.emit(True)
      self.initiateReflectivityPlot.emit(True)

  @log_call
  def setNorm(self, do_plot=True, do_remove=True):
    '''
    Add dataset to the available normalizations or clear the normalization list.
    '''
    if self._not_for_liqref('direct beam from a run'):
      return
    if self.refl is None:
      return
    if str(self.active_data.number) not in self.ref_norm:
      lamda=self.active_data.lambda_center
      if type(self.active_data.number) is list:
        number='['+",".join(map(str, self.active_data.number))+']'
      else:
        number=str(self.active_data.number)
      opts=self.refl.options
      self.ref_norm[number]=self.refl
      idx=sorted(self.ref_norm.keys()).index(number)
      self.ui.normalizeTable.insertRow(idx)
      item=QtWidgets.QTableWidgetItem(number)
      item.setForeground(QtGui.QBrush(QtGui.QColor(100, 0, 0)))
      item.setBackground(QtGui.QBrush(QtGui.QColor(200, 200, 200)))
      self.ui.normalizeTable.setItem(idx, 0, QtWidgets.QTableWidgetItem(item))
      self.ui.normalizeTable.setItem(idx, 1, QtWidgets.QTableWidgetItem(str(lamda)))
      item=QtWidgets.QTableWidgetItem(str(opts['x_pos']))
      item.setBackground(QtGui.QBrush(QtGui.QColor(200, 200, 200)))
      self.ui.normalizeTable.setItem(idx, 2, QtWidgets.QTableWidgetItem(item))
      self.ui.normalizeTable.setItem(idx, 3, QtWidgets.QTableWidgetItem(str(opts['x_width'])))
      item=QtWidgets.QTableWidgetItem(str(opts['y_pos']))
      item.setBackground(QtGui.QBrush(QtGui.QColor(200, 200, 200)))
      self.ui.normalizeTable.setItem(idx, 4, QtWidgets.QTableWidgetItem(item))
      self.ui.normalizeTable.setItem(idx, 5, QtWidgets.QTableWidgetItem(str(opts['y_width'])))
      item=QtWidgets.QTableWidgetItem(str(opts['bg_pos']))
      item.setBackground(QtGui.QBrush(QtGui.QColor(200, 200, 200)))
      self.ui.normalizeTable.setItem(idx, 6, QtWidgets.QTableWidgetItem(item))
      self.ui.normalizeTable.setItem(idx, 7, QtWidgets.QTableWidgetItem(str(opts['bg_width'])))
      self.ui.normalizationLabel.setText(u",".join(map(str, sorted(self.ref_norm.keys()))))
      self.ui.normalizeTable.resizeColumnsToContents()
      # Remember the direct-beam role's region so a later DB load mirrors
      # it instead of a stale refl region (prompt-30).  Captured from the
      # stored object's options, not the spinboxes, so it is correct even
      # when setNorm is driven by loadExtraction (self.refl is a parsed
      # norm whose options do not match the current UI).
      self.region_db=ExtractionRegion.from_options(self.refl.options)
      self.active_role='db'
    elif do_remove:
      if type(self.active_data.number) is list:
        number='['+",".join(map(str, self.active_data.number))+']'
      else:
        number=str(self.active_data.number)
      idx=sorted(self.ref_norm.keys()).index(number)
      del(self.ref_norm[number])
      self.ui.normalizeTable.removeRow(idx)
      self.ui.normalizationLabel.setText(u",".join(map(str, sorted(self.ref_norm.keys()))))
    # Persist the new direct-beam list so a subsequent crash doesn't lose
    # DBs the user has set but not yet attached to a data run (Fault 3).
    try:
      self.updateStateFile()
    except Exception:
      debug('updateStateFile failed after setNorm', exc_info=True)
    if do_plot:
      self.initiateReflectivityPlot.emit(False)

  @log_both
  def getNorm(self, data=None):
    '''
    Return a fitting normalization (same ToF channels and wavelength) for
    a dataset.
    '''
    if self.active_data is None:
      return None
    fittings=[]
    indices=[]
    if data is None:
      data=self.active_data[self.active_channel]
    for index, norm in sorted(self.ref_norm.items()):
      if len(norm.Rraw)==len(data.tof) and round(norm.lambda_center-data.lambda_center, 3)==0.:
        fittings.append(norm)
        indices.append(str(index))
    if len(fittings)==0:
      return None
    elif len(fittings)==1:
      return fittings[0]
    elif str(self.active_data.number) in indices:
      return fittings[indices.index(str(self.active_data.number))]
    elif self.ui.actionAutoNorm.isChecked():
      # select normalization file with closest slit sizes
      weights=[]
      s1, s2, s3=data.slit1_width, data.slit2_width, data.slit3_width
      for norm in fittings:
        normds=NXSData(norm.origin[0], **norm.read_options)[norm.origin[1]]
        ns1, ns2, ns3=normds.slit1_width, normds.slit2_width, normds.slit3_width
        sdiff=abs(s1-ns1)+abs(s2-ns2)+abs(s3-ns3)
        weights.append(sdiff)
      normidx=weights.index(min(weights))
      self._norm_selected=normidx
      return fittings[self._norm_selected]
    else:
      if self._norm_selected is None:
        result=QtWidgets.QInputDialog.getItem(self, 'Select Normalization',
                                          'There are more than one normalizations\n'
                                          'for this wavelength available,\nplease select one:',
                                          indices, editable=False)
        if not result[1]:
          return None
        else:
          self._norm_selected=indices.index(result[0])
      return fittings[self._norm_selected]

  @log_call
  def clearNormList(self):
    '''
    Remove all items from the reduction list.
    '''
    self.ui.normalizeTable.setRowCount(0)
    self.ui.normalizationLabel.setText(u"Unset")
    self.ref_norm={}
    # Persist the cleared state (Fault 3)
    try:
      self.updateStateFile()
    except Exception:
      debug('updateStateFile failed after clearNormList', exc_info=True)

  @log_call
  def normalizeTotalReflection(self):
    '''
    Extract the scaling factor from the reflectivity curve.
    '''
    if self._not_for_liqref('total reflection'):
      return
    if self.refl is None or not self.refl.options['normalization']:
      warning('Please select a dataset with total reflection plateau\nand normalization.',
              extra={'title': 'Select other dataset'})
      return
    with self.busy(u'Normalizing scaling...'):
      self.auto_change_active=True
      if len(self.reduction_list)>0:
        # try to match both datasets by fitting a polynomiral to the overlapping region
        rescale, xfit, yfit=get_scaling(self.refl, self.reduction_list[-1],
                                        self.ui.addStitchPoints.value(),
                                        polynom=self.ui.polynomOrder.value())
        self.ui.refScale.setValue(self.ui.refScale.value()+log10(rescale)) #change the scaling factor
        self.initiateReflectivityPlot.emit(False)
        self.ui.refl.plot(xfit, yfit, '-r', lw=2)
      else:
        # normalize total reflection plateau
        # Start from low Q and search for the critical edge
        wmean, npoints=get_total_reflection(self.refl, return_npoints=True)
        self.ui.refScale.setValue(self.ui.refScale.value()+log10(wmean)) #change the scaling factor
        self.initiateReflectivityPlot.emit(False)
        # show a line in the plot corresponding to the extraction region
        first=len(self.refl.R)-self.ui.rangeStart.value()
        Q=self.refl.Q[:first][self.refl.R[:first]>0]
        totref=Line2D([Q.min(), Q[npoints]], [1., 1.], color='red')
        self.ui.refl.canvas.ax.add_line(totref)
      self.auto_change_active=False
      self.ui.refl.draw()

  @log_call
  def addRefList(self, do_plot=True):
    '''
    Collect information about the current extraction settings and store them
    in the list of reduction items.
    '''
    data=self.active_data[0] if self.active_data is not None and len(self.active_data)>0 else None
    if results.is_liqref(data) and isinstance(self.refl, LiqrefReflectivity) and self.liqref.angles():
      # a LIQREF run looked at, its LIQREF result, a sequence open: the run is added as its last angle (K7, B8)
      self._add_angle(data.number)
      return
    if self._not_for_liqref('reduction table'):
      return
    self._table_to_magref()
    if self.refl is None:
      return
    if self.refl.options['normalization'] is None:
      warning(u"You can only add reflectivities (λ normalized)!",
              extra={'title': u'Data not normalized'})
      return
    # collect current settings
    channels=self.channels
    if self.reduction_list==[]:
      self.ref_list_channels=list(channels)
    elif self.ref_list_channels!=channels:
      warning(u'''The active dataset has not the same states as the ones already in the list:

%s  ≠  %s'''%(u" / ".join(channels), u' / '.join(self.ref_list_channels)),
             extra={'title': u'Wrong Channels'})
      return
    # options used for the extraction
    opts=self.refl.options

    try:
      Pstart=len(self.refl.R)-where(self.refl.R>0)[0][-1]-1
      Pend=where(self.refl.R>0)[0][0]
    except IndexError:
      # for the rare case of reflectivity with no counts catch the exception
      Pstart=0
      Pend=0
    opts['P0']=max(Pstart, opts['P0'])
    opts['PN']=max(Pend, opts['PN'])

    if len(self.reduction_list)==0:
      # use the same y region for all following datasets (can be changed by user if desired)
      self.ui.actionAutoYLimits.setChecked(False)
    self.reduction_list.append(self.refl)
    # Remember the reflectivity role's region (prompt-30) from the stored
    # object's options, so a later refl load mirrors it and a DB load does
    # not inherit it.
    self.region_refl=ExtractionRegion.from_options(self.refl.options)
    self.active_role='refl'
    self.ui.reductionTable.setRowCount(len(self.reduction_list))
    idx=len(self.reduction_list)-1
    self.auto_change_active=True

    item=QtWidgets.QTableWidgetItem(opts['number'])
    item.setForeground(QtGui.QBrush(QtGui.QColor(100, 0, 0)))
    item.setBackground(QtGui.QBrush(QtGui.QColor(200, 200, 200)))
    self.ui.reductionTable.setItem(idx, 0, item)
    self.ui.reductionTable.setItem(idx, 1,
                                   QtWidgets.QTableWidgetItem("%.4f"%(opts['scale'])))
    self.ui.reductionTable.setItem(idx, 2,
                                   QtWidgets.QTableWidgetItem(str(opts['P0'])))
    self.ui.reductionTable.setItem(idx, 3,
                                   QtWidgets.QTableWidgetItem(str(opts['PN'])))
    item=QtWidgets.QTableWidgetItem(str(opts['x_pos']))
    item.setBackground(QtGui.QBrush(QtGui.QColor(200, 200, 200)))
    self.ui.reductionTable.setItem(idx, 4, item)
    self.ui.reductionTable.setItem(idx, 5,
                                   QtWidgets.QTableWidgetItem(str(opts['x_width'])))
    item=QtWidgets.QTableWidgetItem(str(opts['y_pos']))
    item.setBackground(QtGui.QBrush(QtGui.QColor(200, 200, 200)))
    self.ui.reductionTable.setItem(idx, 6, item)
    self.ui.reductionTable.setItem(idx, 7,
                                   QtWidgets.QTableWidgetItem(str(opts['y_width'])))
    item=QtWidgets.QTableWidgetItem(str(opts['bg_pos']))
    item.setBackground(QtGui.QBrush(QtGui.QColor(200, 200, 200)))
    self.ui.reductionTable.setItem(idx, 8, item)
    self.ui.reductionTable.setItem(idx, 9,
                                   QtWidgets.QTableWidgetItem(str(opts['bg_width'])))
    self.ui.reductionTable.setItem(idx, 10,
                                   QtWidgets.QTableWidgetItem(str(opts['dpix'])))
    self.ui.reductionTable.setItem(idx, 11,
                                   QtWidgets.QTableWidgetItem("%.4f"%opts['tth']))
    self.ui.reductionTable.setItem(idx, 12,
                                   QtWidgets.QTableWidgetItem(str(opts['normalization'].options['number'])))
    self.ui.reductionTable.resizeColumnsToContents()
    self.auto_change_active=False
    # emit signals
    self.reflectivityUpdated.emit(do_plot)
    if do_plot:
      self.initiateReflectivityPlot.emit(True)

  @log_input
  def reductionTableChanged(self, item):
    '''
    Perform action upon change in data reduction list.
    '''
    if self.auto_change_active:
      return
    if self._table_sequence:
      # a cell of a LIQREF sequence's table (K7, B7)
      self._sequence_cell_changed(item)
      return
    with self.busy(u'Updating reduction table...'):
      entry=item.row()
      column=item.column()
      refl=self.reduction_list[entry]
      options=dict(refl.options)
      # reset options that can't be changed
      if column==0:
        item.setText(str(options['number']))
        return
      elif column==12:
        item.setText(str(options['normalization'].options['number']))
        return
      # update settings from selected option
      elif column in [1, 4, 5, 6, 7, 8, 9, 10]:
        key=[None, 'scale', None, None,
             'x_pos', 'x_width',
             'y_pos', 'y_width',
             'bg_pos', 'bg_width',
             'dpix'][column]
        try:
          options[key]=float(item.text())
        except ValueError:
          item.setText(str(options[key]))
        else:
          refl_new=self.recalculateReflectivity(refl, options)
          self.reduction_list[entry]=refl_new
      elif column==2:
        try:
          refl.options['P0']=int(item.text())
        except ValueError:
          item.setText(str(options['P0']))
      elif column==3:
        try:
          refl.options['PN']=int(item.text())
        except ValueError:
          item.setText(str(options['PN']))
      elif column==11:
        try:
          options['tth']=float(item.text())
        except ValueError:
          item.setText(str(options['tth']))
        else:
          refl_new=self.recalculateReflectivity(refl, options)
          self.reduction_list[entry]=refl_new
      self.ui.reductionTable.resizeColumnsToContents()
      self.reflectivityUpdated.emit(True)
      self.initiateReflectivityPlot.emit(True)

  @log_call
  def changeActiveChannel(self):
    '''
    The overview and reflectivity channel was changed. This
    recalculates already extracted reflectivities.
    '''
    selection=0
    for i in range(12):
      if getattr(self.ui, 'selectedChannel%i'%i).isChecked():
        selection=i
    if selection>=len(self.channels):
      return
    with self.busy(u'Switching channel...'):
      self.active_channel=self.channels[selection]
      if self.active_channel in self.ref_list_channels:
        for i, refli in enumerate(self.reduction_list):
          refli=self.recalculateReflectivity(refli)
          self.reduction_list[i]=refli
      self.updateLabels()
      self.plotActiveTab()
      self.initiateProjectionPlot.emit(False)
      self.initiateReflectivityPlot.emit(False)

  @log_call
  def clearRefList(self, do_plot=True):
    '''
    Remove all items from the reduction list.
    '''
    self._table_to_magref()
    with self.busy(u'Clearing reduction list...'):
      self.reduction_list=[]
      self.ui.reductionTable.setRowCount(0)
      self.ui.actionAutoYLimits.setChecked(True)
      # Re-enable off-spec intensity auto-fit: the next preview after
      # the user adds a new refl should fit Imin/Imax to that data,
      # not to whatever bounds the previous reduction left in the
      # spinboxes.  See plan/prompt-35-todo.md N5.
      self._offspec_auto_fit_pending=True
      self.reflectivityUpdated.emit(do_plot)
      if do_plot:
        self.initiateReflectivityPlot.emit(False)
    self._table_mode()  # the table decided again (K7, B10)

  @log_call
  def removeRefList(self):
    '''
    Remove one item from the reduction list.
    '''
    if self._table_sequence:
      # the current row's angle taken out of the LIQREF sequence (K7, B8)
      self._remove_angle()
      return
    index=self.ui.reductionTable.currentRow()
    if index<0:
      return
    with self.busy(u'Removing dataset...'):
      self.reduction_list.pop(index)
      self.ui.reductionTable.removeRow(index)
      #self.ui.reductionTable.setRowCount(0)
      self.reflectivityUpdated.emit(True)
      self.initiateReflectivityPlot.emit(False)

  @log_call
  def overwriteDirectBeam(self):
    '''
    Take the active x0 and Dangle values as overwrite parameters
    to be used with other datasets as well.
    '''
    self.auto_change_active=True
    self.ui.directPixelOverwrite.setValue(self.ui.refXPos.value())
    self.ui.dangle0Overwrite.setText(str(self.active_data[self.active_channel].dangle))
    self.auto_change_active=False
    self.overwriteChanged()

  @log_call
  def clearOverwrite(self):
    '''
    Reset overwrite to use values from the .nxs files.
    '''
    self.auto_change_active=True
    self.ui.directPixelOverwrite.setValue(-1)
    self.ui.dangle0Overwrite.setText("None")
    self.auto_change_active=False
    self.overwriteChanged()

  @log_call
  def overwriteChanged(self):
    '''
    Recalculate reflectivity based on changed overwrite parameters.
    '''
    if not self.auto_change_active and self.active_data is not None:
      self._activity_transient(u'Applying overwrite parameters...')
      self.updateLabels()
      self.calcReflParams()
      self.initiateProjectionPlot.emit(True)
      self.initiateReflectivityPlot.emit(True)

  @log_call
  def reduceDatasets(self):
    '''
    Open a dialog to select reduction options for the current list of
    reduction items.
    '''
    if len(self.reduction_list)==0:
      warning(u'Please select at least\none dataset to reduce.',
              extra={'title': u'Select a dataset'})
      return
    # No wait cursor: the dialog is interactive and runs its own progress.
    with self.busy(u'Opening reduction options...', show_cursor=False):
      dialog=ReduceDialog(self, self.ref_list_channels, self.reduction_list)
      dialog.exec_()
      dialog.deleteLater()

  @log_call
  def quickReduce(self):
    '''
    Reduce the current list of reduction items using the last options.
    '''
    if len(self.reduction_list)==0:
      warning(u'Please select at least\none dataset to reduce.',
              extra={'title': u'Select a dataset'})
      return
    with self.busy(u'Reducing datasets...'):
      reducer=Reducer(self, self.ref_list_channels, self.reduction_list)
      reducer.execute()

  @log_call
  def exportRawData(self):
    '''
    Save the intensity of the current dataset into an ASXII file.
    '''
    if self._not_for_liqref('raw export'):
      return
    if self.refl is None:
      return
    name=QtWidgets.QFileDialog.getSaveFileName(parent=self, caption=u'Select export file name',
                                     filter='ASCII files (*.dat);;All files (*.*)')
    name=name[0]
    if name!='':
      name=str(name)
    else:
      return
    with self.busy(u'Exporting raw data...'):
      refl=self.refl
      header=HeaderCreator([refl])
      with open(name, 'wb') as f:
        f.write((header.as_comments()%{'datatype': 'RawData',
                                      'indices': refl.options['number'],
                                      'states': self.active_channel}).encode('utf8'))
        f.write(header.get_data_comment([u'λ', u'I', u'dI', u'I_norm', u'dI_norm', u'BG', u'dBG',
                                         u'(I-BG)', u'd(I-BG)'],
                                        [u'Å', u'cts', u'cts',
                                         u'cts/(pC*pix)', u'cts/(pC*pix)',
                                         u'cts/(pC*pix)', u'cts/(pC*pix)',
                                         u'cts/(pC*pix)', u'cts/(pC*pix)',
                                         ]).encode('utf8'))
        savetxt(f, array([refl.lamda, refl.Iraw, refl.dIraw, refl.I, refl.dI,
                          refl.BG, refl.dBG, refl.Rraw, refl.dRraw]).T, delimiter='\t', fmt='%-18e')

  def plotMouseEvent(self, event):
    '''
    Show the mouse position of any plot in the main window
    status bar, as the single plot status indicator is only
    visible for larger plot toolbars.
    '''
    if event.inaxes is None:
      return
    self.x_position_indicator.setText(u" x=%g"%event.xdata)
    self.y_position_indicator.setText(u" y=%g"%event.ydata)

  def plotRelese(self, event):
    self._picked_line=None
    if self._band_drag is not None:
      # the end of a drag in sequence mode: the model changed once, and the drawing asked for (K9, B8)
      self._band_drag=None
      if self._band_run is not None and self._commit_bands():
        self.trigger('initiateReflectivityPlot', False)

  def _band_motion_ends(self, event):
    '''
    In sequence mode the one question the four handlers ask of an event before anything else: is a button held? (K9,
    B8). Where the event has ``buttons`` and it is not None (matplotlib's set of the buttons held, which it gives every
    motion), a button is held where that set is not empty; otherwise (a press, or an event without it) where
    ``button`` is not None: matplotlib gives a motion the last press's ``button`` until a release is processed. At an
    event at which no button is held nothing is taken or moved, and a drag whose release did not arrive ends as the
    release ends it. True where no button is held.
    '''
    buttons=getattr(event, 'buttons', None)
    if (bool(buttons) if buttons is not None else event.button is not None):
      return False
    if self._band_drag is not None:
      self.plotRelese(event)
    return True

  def plotPickX(self, event):
    '''
    Plot for x-projection has been clicked.
    '''
    if self._band_run is not None:
      if not self._band_motion_ends(event) and not self.ui.x_project.toolbar.mode and event.xdata is not None:
        self._band_pick(event, event.xdata)
      return
    if event.button is not None and not self.ui.x_project.toolbar.mode and \
        event.xdata is not None:
      if event.button==1:
        xcen=self.ui.refXPos.value()
        bgc=self.ui.bgCenter.value()
        bgw=self.ui.bgWidth.value()
        bgl=bgc-bgw/2.
        bgr=bgc+bgw/2.
        dists=[abs(event.xdata-item) for item in [xcen, bgl, bgr]]
        min_dist=dists.index(min(dists))
        pl=self._picked_line
        if pl=='bgl' or (pl is None and min_dist==1):
          # left of right background bar and closer to left one
          bgl=event.xdata
          bgc=(bgr+bgl)/2.
          bgw=(bgr-bgl)
          self.auto_change_active=True
          self.ui.bgCenter.setValue(bgc)
          self.auto_change_active=False
          self.ui.bgWidth.setValue(bgw)
          self._picked_line='bgl'
        elif pl=='bgr' or (pl is None and min_dist==2):
          # left of right background bar or closer to right background than peak
          bgr=event.xdata
          bgc=(bgr+bgl)/2.
          bgw=(bgr-bgl)
          self.auto_change_active=True
          self.ui.bgCenter.setValue(bgc)
          self.auto_change_active=False
          self.ui.bgWidth.setValue(bgw)
          self._picked_line='bgr'
        else:
          self.ui.refXPos.setValue(event.xdata)
          self._picked_line='xpos'
      elif event.button==3:
        self.ui.refXWidth.setValue(abs(self.ui.refXPos.value()-event.xdata)*2.)

  def plotPickY(self, event):
    '''
    Plot for y-projection has been clicked.
    '''
    if self._band_run is not None:
      if self._band_motion_ends(event) or self._shown_bands.low_resolution is None:
        return
      if event.button==1 and not self.ui.y_project.toolbar.mode and event.xdata is not None:
        self._band_drag=self._band_drag or 'low'
    if event.button==1 and not self.ui.y_project.toolbar.mode and \
        event.xdata is not None:
      ypos=self.ui.refYPos.value()
      yw=self.ui.refYWidth.value()
      yl=ypos-yw/2.
      yr=ypos+yw/2.
      pl=self._picked_line
      if pl=='yl' or (pl is None and abs(event.xdata-yl)<abs(event.xdata-yr)):
        yl=event.xdata
        self._picked_line='yl'
      else:
        yr=event.xdata
        self._picked_line='yr'
      ypos=(yr+yl)/2.
      yw=(yr-yl)
      self.auto_change_active=True
      self.ui.refYPos.setValue(ypos)
      self.auto_change_active=False
      self.ui.refYWidth.setValue(yw)

  def plotPickXY(self, event):
    '''
    Plot for xy-map has been clicked.
    '''
    if self._band_run is not None:
      if self._band_motion_ends(event):
        return
      shown=self._shown_bands
      if (event.button==1 and shown.peak is None) or (event.button==3 and shown.low_resolution is None) or \
          event.button not in (1, 3) or self.ui.xy_overview.toolbar.mode:
        return
      self._band_drag=self._band_drag or ('centre' if event.button==1 else 'low')
    if event.button==1 and not self.ui.xy_overview.toolbar.mode and \
        event.xdata is not None:
      self.ui.refXPos.setValue(event.xdata)
    elif event.button==3 and not self.ui.xy_overview.toolbar.mode and \
        event.ydata is not None:
      ypos=self.ui.refYPos.value()
      yw=self.ui.refYWidth.value()
      yl=ypos-yw/2.
      yr=ypos+yw/2.
      pl=self._picked_line
      if pl=='yl' or (pl is None and abs(event.ydata-yl)<abs(event.ydata-yr)):
        yl=event.ydata
        self._picked_line='yl'
      else:
        yr=event.ydata
        self._picked_line='yr'
      ypos=(yr+yl)/2.
      yw=(yr-yl)
      self.auto_change_active=True
      self.ui.refYPos.setValue(ypos)
      self.auto_change_active=False
      self.ui.refYWidth.setValue(yw)

  def plotPickXToF(self, event):
    if self._band_run is not None:
      if not self._band_motion_ends(event) and not self.ui.xtof_overview.toolbar.mode and event.ydata is not None:
        self._band_pick(event, event.ydata)
      return
    if event.button==1 and not self.ui.xtof_overview.toolbar.mode and \
        event.ydata is not None:
        xcen=self.ui.refXPos.value()
        bgc=self.ui.bgCenter.value()
        bgw=self.ui.bgWidth.value()
        bgl=bgc-bgw/2.
        bgr=bgc+bgw/2.
        dists=[abs(event.ydata-item) for item in [xcen, bgl, bgr]]
        min_dist=dists.index(min(dists))
        pl=self._picked_line
        if pl=='bgl' or (pl is None and min_dist==1):
          # left of right background bar and closer to left one
          bgl=event.ydata
          bgc=(bgr+bgl)/2.
          bgw=(bgr-bgl)
          self.auto_change_active=True
          self.ui.bgCenter.setValue(bgc)
          self.auto_change_active=False
          self.ui.bgWidth.setValue(bgw)
          self._picked_line='bgl'
        elif pl=='bgr' or (pl is None and min_dist==2):
          # left of right background bar or closer to right background than peak
          bgr=event.ydata
          bgc=(bgr+bgl)/2.
          bgw=(bgr-bgl)
          self.auto_change_active=True
          self.ui.bgCenter.setValue(bgc)
          self.auto_change_active=False
          self.ui.bgWidth.setValue(bgw)
          self._picked_line='bgr'
        else:
          self.ui.refXPos.setValue(event.ydata)
          self._picked_line='xpos'
    elif event.button==3 and not self.ui.xtof_overview.toolbar.mode and \
        event.ydata is not None:
      xpos=self.ui.refXPos.value()
      self.ui.refXWidth.setValue(abs(xpos-event.ydata)*2.)

  def scaleOnPlot(self, event):
    if self._table_sequence:
      # the table shows a LIQREF sequence: no cell is written (K7, B10)
      return
    steps=event.step
    xpos=event.xdata
    if xpos is None:
      return
    for i, refl in enumerate(self.reduction_list):
      if (refl.Q[refl.options['PN']]>xpos):
        Ival=refl.options['scale']
        if self._control_down:
          Inew=Ival*10**(0.05*steps)
        else:
          Inew=Ival*10**(0.01*steps)
        self.ui.reductionTable.setItem(i, 1,
                                   QtWidgets.QTableWidgetItem("%.4f"%(Inew)))

  def changeColorScale(self, event):
    '''
      Change the intensity limits of a map plot with the mouse wheel.
    '''
    canvas=None
    for plot in [self.ui.xy_overview, self.ui.xtof_overview]:
      if plot.canvas is event.canvas:
        canvas=[plot]
    if event.canvas in [self.ui.xy_pp.canvas, self.ui.xy_mp.canvas,
                        self.ui.xy_pm.canvas, self.ui.xy_mm.canvas]:
      canvas=[self.ui.xy_pp, self.ui.xy_mp, self.ui.xy_pm, self.ui.xy_mm]
    if event.canvas in [self.ui.xtof_pp.canvas, self.ui.xtof_mp.canvas,
                        self.ui.xtof_pm.canvas, self.ui.xtof_mm.canvas]:
      canvas=[self.ui.xtof_pp, self.ui.xtof_mp, self.ui.xtof_pm, self.ui.xtof_mm]
    if not (canvas and canvas[0].cplot):
      return
    clim=canvas[0].cplot.get_clim()
    for canv in canvas:
      if canv.cplot is None:
        continue
      if self._control_down:
        canv.cplot.set_clim(min(clim[1]*0.9, clim[0]*10**(0.05*event.step)), clim[1])
      else:
        canv.cplot.set_clim(clim[0], max(clim[0]*1.1, clim[1]*10**(0.05*event.step)))
      canv.draw()

  def keyPressEvent(self, event):
    if event.modifiers()==QtCore.Qt.ControlModifier:
      self._control_down=True
    else:
      self._control_down=False

  def keyReleaseEvent(self, event):
    self._control_down=False

  def updateEventReadout(self, progress):
    '''
    When reading event mode data this is the callback
    used after each finished channel to indicate the progress.
    '''
    self.eventProgress.setValue(int(progress*100))
    # make sure the update is shown in the interface
    self.eventProgress.update()
    # pump the Qt event loop so the UI stays responsive during multi-file loading
    now = time()
    if now - self._last_event_update > 0.2:
      self._last_event_update = now
      app = QtWidgets.QApplication.instance()
      if app:
        app.processEvents()

####### Calculations and data treatment

  def updateStateFile(self, ignore=None):
    # Always include direct beams the user has set even if no data run
    # uses them as normalization yet (Fault 3).  Without this they would
    # be silently dropped on the next crash-recovery cycle.
    extra_norms=list(self.ref_norm.values()) if self.ref_norm else []
    with open(paths.STATE_FILE, 'wb') as sfile:
      sfile.write((u'Running PID %i\n'%os.getpid()).encode('utf8'))
      if len(self.reduction_list)>0 or extra_norms:
        sfile.write(str(HeaderCreator(self.reduction_list,
                                      extra_norms=extra_norms)).encode('utf8'))

  def _read_region_from_ui(self):
    '''Snapshot the current extraction-region spinboxes into an
    ``ExtractionRegion`` (``scale`` linear, as in ``Reflectivity.options``).'''
    return ExtractionRegion(
      x_pos=self.ui.refXPos.value(),
      x_width=self.ui.refXWidth.value(),
      y_pos=self.ui.refYPos.value(),
      y_width=self.ui.refYWidth.value(),
      bg_pos=self.ui.bgCenter.value(),
      bg_width=self.ui.bgWidth.value(),
      scale=10**self.ui.refScale.value(),
      )

  def _apply_region_to_ui(self, region):
    '''Mirror an ``ExtractionRegion`` into the spinboxes without firing the
    change handlers (guarded by ``auto_change_active``).'''
    old=self.auto_change_active
    self.auto_change_active=True
    self.ui.refXPos.setValue(region.x_pos)
    self.ui.refXWidth.setValue(region.x_width)
    self.ui.refYPos.setValue(region.y_pos)
    self.ui.refYWidth.setValue(region.y_width)
    self.ui.bgCenter.setValue(region.bg_pos)
    self.ui.bgWidth.setValue(region.bg_width)
    if region.scale>0:
      self.ui.refScale.setValue(log10(region.scale))
    self.auto_change_active=old

  def _active_file_number(self):
    '''Return the active file's run-number key (matching the format stored
    in ``ref_norm`` / ``reduction_list``), or None if no file is loaded.'''
    if self.active_data is None:
      return None
    if type(self.active_data.number) is list:
      return '['+",".join(map(str, self.active_data.number))+']'
    return str(self.active_data.number)

  def _active_file_role(self):
    '''Return ``'db'`` if the active file is a saved direct beam, ``'refl'``
    if a saved reflectivity, else ``None`` (unclassified / fresh).'''
    data=self.active_data[0] if self.active_data is not None and len(self.active_data)>0 else None
    if results.is_liqref(data):
      # a LIQREF dataset's bands are its sequence's: the two role regions are neither read nor written (K9, B6)
      return None
    number=self._active_file_number()
    if number is None:
      return None
    if number in self.ref_norm:
      return 'db'
    for refl in self.reduction_list:
      r_num=refl.options.get('number')
      if r_num is None:
        continue
      if isinstance(r_num, list):
        r_num='['+",".join(map(str, r_num))+']'
      if str(r_num)==number:
        return 'refl'
    return None

  def _active_file_is_known(self):
    """Return True if the active file's run number is already saved as a
    direct beam (in ``ref_norm``) or as a reflectivity (in
    ``reduction_list``).

    Used by ``calcReflParams`` to decide whether the active file is a
    "fresh" file (in which case stale UI widths must NOT be reused) or
    one the user has already classified (in which case the user's stored
    extraction region should be left alone).
    """
    return self._active_file_role() is not None

  @log_call
  def _applyRoleRegion(self):
    '''On file load, mirror the active file's *role* region into the
    spinboxes when the role changes (prompt-30).

    Only a role *switch* (db<->refl) re-seeds the spinboxes, so reloading
    a file of the same role leaves user-tuned / auto-fit values intact
    (no regression to refl-stitching or Fix A's fresh-file Y reseed).
    Fresh (unclassified) files keep ``calcReflParams``' auto-fit region.
    '''
    role=self._active_file_role()
    if role is None:
      return
    if role!=self.active_role:
      self._apply_region_to_ui(self.region_db if role=='db' else self.region_refl)
    self.active_role=role

  @log_call
  def calcReflParams(self):
    '''
    Calculate x and y regions for reflectivity extraction and put them in the
    entry fields.

    When the active file is "fresh" (not yet stored as a direct beam or
    refl) the auto-Y region is **always** reseeded from the data, even if
    ``actionAutoYLimits`` is off.  This prevents widths from a
    previously-active refl bleeding into a newly-loaded direct beam
    (Fault A from ``plan/prompt-28.2-todo.md`` — 44035 inheriting
    44160's ``x_width=17 / y_width=55``).  Files the user has already
    classified keep their stored region (refl-stitching workflow
    unchanged).
    '''
    if self._band_mode():
      # a run of the window's LIQREF sequence: its bands are the sequence's, shown and said (K9, B6)
      self.y_bg=0.
      return
    if self._not_for_liqref('automatic regions', dataset_only=True):
      # the band widgets and the kept peak finder are left as they are
      self.y_bg=0.
      return
    data=self.active_data[self.active_channel]
    fresh_file=not self._active_file_is_known()
    self.auto_change_active=True
    if self.ui.actionAutomaticXPeak.isChecked():
      # locate peaks using CWT peak finder algorithm
      try:
        dangle0_overwrite=float(self.ui.dangle0Overwrite.text())
      except ValueError:
        dangle0_overwrite=None
      x_peak, self.pf=get_xpos(data, dangle0_overwrite,
                               self.ui.directPixelOverwrite.value(),
                               snr=self.ui.pfSNR.value(),
                               min_width=self.ui.pfMinWidth.value(),
                               max_width=self.ui.pfMaxWidth.value(),
                               ridge_length=self.ui.pfRidgeLength.value(),
                               return_pf=True)
      self.ui.refXPos.setValue(x_peak)

    if fresh_file:
      # A never-classified file must auto-fit its own x_width rather than keep
      # whatever the spinbox last showed (typically a previous refl's narrow
      # stripe).  Use the wide 'db' (tails) stripe: a fresh file is normally a
      # direct beam being classified, and AC1 wants fresh 44035 -> x_width~24,
      # not an inherited 17.  Only the *width* comes from here; x_pos stays with
      # get_xpos (CWT) above.  A file later classified as a refl picks up its
      # narrow role width via addRefList/_applyRoleRegion.
      x_width=get_xregion(data, 'db')[1]
      self.ui.refXWidth.setValue(x_width)

    if self.ui.actionAutoYLimits.isChecked() or fresh_file:
      # find the central peak region with intensities larger than 10% of maximum.
      # ``fresh_file`` overrides the AutoYLimits toggle so a never-classified
      # file always gets file-appropriate widths rather than whatever the UI
      # was last showing (a refl's narrow region, say).
      y_center, y_width, self.y_bg=get_yregion(data)
      self.ui.refYPos.setValue(y_center)
      self.ui.refYWidth.setValue(y_width)
    else:
      self.y_bg=0.
    self.auto_change_active=False

  def visualizePeakfinding(self):
    '''
    Show a graphical representation of the peakfinder process.
    '''
    with self.busy(u'Visualizing peak finding...'):
      self.pf.visualize(snr=self.ui.pfSNR.value(),
                        min_width=self.ui.pfMinWidth.value(),
                        max_width=self.ui.pfMaxWidth.value(),
                        ridge_length=self.ui.pfRidgeLength.value())


  def recalculateReflectivity(self, old_object, overwrite_options=None):
    '''
    Use parameters to calculate and return the reflectivity
    of one file.
    '''
    if type(old_object.origin) is list:
      filenames=[origin[0] for origin in old_object.origin]
      data=NXSMultiData(filenames, **old_object.read_options)[self.active_channel]
    else:
      filename, _channel=old_object.origin
      data=NXSData(filename, **old_object.read_options)[self.active_channel]
    if overwrite_options:
      refl=results.reflectivity(data, **overwrite_options)
    else:
      refl=results.reflectivity(data, **old_object.options)
    return refl

###### Window initialization and exit

  def readSettings(self):
    '''
    Restore window and dock geometry.
    '''
    # setup a file in the users directroy making sure the application is not run twice
    # the file also stores the current working state for reload after a crash (reduced data)
    if os.path.exists(paths.STATE_FILE):
      _result=QtWidgets.QMessageBox.warning(self, "Previous Crash",
"""There is a state file but no running process for it,
this could indicate a previous crash.

Do you want to try to restore the working reduction list?""",
          buttons=QtWidgets.QMessageBox.Yes|QtWidgets.QMessageBox.No)
      if _result==QtWidgets.QMessageBox.Yes:
        with open(paths.STATE_FILE, 'r') as _fh:
          self._pending_header=_fh.read()
        QtCore.QTimer.singleShot(1500, self.loadExtraction)
    with open(paths.STATE_FILE, 'w') as _fh:
      _fh.write('Running PID %i\n'%os.getpid())
    # read window settings
    debug('Applying GUI configuration')
    if gui.geometry is not None:
      geometry = gui.geometry
      if isinstance(geometry, str):
        geometry = geometry.encode('latin-1')
      self.restoreGeometry(QtCore.QByteArray(geometry))
    if gui.state is not None:
      state = gui.state
      if isinstance(state, str):
        state = state.encode('latin-1')
      self.restoreState(QtCore.QByteArray(state))
    if hasattr(self.ui, 'mainSplitter'):
      self.ui.mainSplitter.setSizes(gui.splitters[0])
      self.ui.plotSplitter.setSizes(gui.splitters[2])
    self.ui.overviewSplitter.setSizes(gui.splitters[1])
    self.ui.color_selector.setCurrentIndex(gui.color_selection)
    self.ui.show_colorbars.setChecked(gui.show_colorbars)
    self.ui.normalizeXTof.setChecked(gui.normalizeXTof)
    for i, fig in enumerate([
                            self.ui.xy_overview,
                            self.ui.xtof_overview,
                            self.ui.refl,
                            self.ui.x_project,
                            self.ui.y_project,
                            ]):
      fig.set_config(gui.figure_params[i])

  def _close_open_plots(self):
    '''Close every non-modal plot window we kept alive in ``open_plots``.

    These ``PlotDialog`` windows own matplotlib canvases; if they survive to
    interpreter shutdown they are destroyed after the ``QApplication``, which
    causes a SIGSEGV on exit.  Closing them here releases the C++ resources
    while the event loop is still alive.
    '''
    for dlg in list(self.open_plots):
      try:
        dlg.close()
        dlg.deleteLater()
      except Exception:
        debug('Failed to close plot window on exit', exc_info=True)
    del self.open_plots[:]

  def closeEvent(self, event=None):
    '''
    Save window and dock geometry.
    '''
    # join delay thread
    debug('Shutting down delay trigger')
    if hasattr(self.trigger, 'stay_alive'):
      self.trigger.stay_alive=False
    if hasattr(self.trigger, 'wait'):
      self.trigger.wait()
    del(self.trigger)
    # Close any non-modal plot windows kept alive in open_plots (Reducer
    # result plots, compare/preview dialogs).  Leaving them for interpreter
    # shutdown tears their matplotlib canvases down after the QApplication,
    # which segfaults on exit (Error 139).
    self._close_open_plots()
    debug('Gathering figure and window layout')
    # store geometry and setting parameters
    figure_params=[]
    for fig in [
                self.ui.xy_overview,
                self.ui.xtof_overview,
                self.ui.refl,
                self.ui.x_project,
                self.ui.y_project,
                ]:
      figure_params.append(fig.get_config())

    debug('Storing GUI configuration')
    gui.geometry=self.saveGeometry().data()
    gui.state=self.saveState().data()
    if hasattr(self.ui, 'mainSplitter'):
      gui.splitters=(self.ui.mainSplitter.sizes(), self.ui.overviewSplitter.sizes(), self.ui.plotSplitter.sizes())
    else:
      gui.splitters=(gui.splitters[0], self.ui.overviewSplitter.sizes(), gui.splitters[2])
    gui.color_selection=self.ui.color_selector.currentIndex()
    gui.show_colorbars=self.ui.show_colorbars.isChecked()
    gui.normalizeXTof=self.ui.normalizeXTof.isChecked()
    gui.figure_params=figure_params

    # remove the state file on normal exit
    debug('Removing status file')
    os.remove(paths.STATE_FILE)
    # detach the gui logging handler before closing the window
    debug('Detaching GUI handler')
    from logging import getLogger
    logger=getLogger()
    for handler in logger.handlers:
      if handler.__class__.__name__=='QtHandler':
        logger.removeHandler(handler)
    debug('GUI handler removed, closing window')
    # actually close the window
    QtWidgets.QMainWindow.closeEvent(self, event)

  @log_call
  def open_advanced_background(self):
    '''
    Show a dialog to enter additional options for the background calculation.
    '''
    if self._not_for_liqref('advanced background'):
      return
    with self.busy(u'Opening advanced background...'):
      if self.background_dialog:
        self.background_dialog.show()
      else:
        self.background_dialog=BackgroundDialog(self)
        self.background_dialog.show()
        self.background_dialog.resize(self.background_dialog.width(), self.height())
        self.background_dialog.move(self.background_dialog.pos().x()+self.width(),
                                    self.pos().y())
        if self.refl:
          self.background_dialog.drawXTof()
          self.background_dialog.drawBG()

  @log_call
  def open_compare_window(self):
    with self.busy(u'Opening compare window...'):
      dia=CompareDialog(size=QtCore.QSize(800, 800))
      dia.show()
      self.open_plots.append(dia)

  @log_call
  def open_reduction_preview(self):
    with self.busy(u'Opening reduction preview...'):
      dia=ReductionPreviewDialog(self)
      dia.show()
      self.open_plots.append(dia)

  @log_call
  def open_rawdata_dialog(self):
    if self._not_for_liqref('raw comparison'):
      return
    with self.busy(u'Opening raw data comparison...'):
      dia=RawCompare(self)
      dia.show()

  @log_call
  def open_polarization_window(self):
    with self.busy(u'Opening polarization analysis...'):
      dia=PolarizationDialog(self)
      dia.show()

  @log_call
  def open_nxs_dialog(self):
    if self.active_data is None:
      return
    with self.busy(u'Opening NeXus browser...'):
      dia=NXSDialog(self, self.active_data.origin)
      dia.show()

  @log_call
  def open_logfile_viewer(self):
    with self.busy(u'Opening log viewer...'):
      window=QuicklogWindow(parent=self)
      window.openFile(paths.LOG_FILE)
      window.show()

  def open_database_search(self):
    with self.busy(u'Opening database search...'):
      dia=DatabaseDialog(self)
      dia.datasetSelected.connect(self.fileOpen)
      dia.show()

  @log_call
  def open_filter_dialog(self):
    filter_=u'Reflectivity (*.dat);;All (*.*)'
    names=QtWidgets.QFileDialog.getOpenFileNames(self, u'Select reflectivity file(s)...',
                                             directory=paths.results,
                                             filter=filter_)[0]
    if names:
      filtered_points=[]
      for name in names:
        with open(name, 'rb') as _fh:
          text=_fh.read().decode('utf8')
        header=[]
        for line in text.splitlines():
          if not line.startswith('#'):
            break
          header.append(line)
        header='\n'.join(header)
        try:
          parser=HeaderParser(header)
        except Exception:
          warning('Open file %s:\nCould not evaluate header information, probably the wrong format:\n\n'%
                  name,
              exc_info=True)
          continue
        if not (parser.export_type=='Specular' and len(parser.states_in_file)==1):
          warning('Open file %s:\nThis function only works for reflectivity files with a single spin state.'%
                  name)
          continue
        if 'Filtered Indices' in parser.sections:
          # if opening a already filtered dataset the original is opened with the used filters
          origin=parser.sections['Filtered Indices'][0].split(': ', 1)[1].strip()
          if os.path.exists(origin):
            name=origin
            filtered_points=eval(parser.sections['Filtered Indices'][1].split(': ', 1)[1])

        dia=PointPicker(name, filtered_points)
        result=dia.exec_()
        if result:
          filtered_points=dia.filtered_idxs

  @log_call
  def run_script(self):
    trigger=self.sender()
    name=str(trigger.text())
    info(u'Executing script "%s"...'%name)
    code=self._extension_scripts[name]
    gls={'app': QtWidgets.QApplication.instance(), 'gui': self, 'data': self.active_data}
    exec(code, gls)

  def helpDialog(self):
    '''
    Open a HTML page with the program documentation and place it on the right
    side of the current screen.
    '''
    dia=QtWidgets.QDialog(self)
    dia.setWindowTitle(u'QuickNXS Manual')
    verticalLayout=QtWidgets.QVBoxLayout(dia)
    dia.setLayout(verticalLayout)
    if QtWebKit is not None:
      webview=QtWebKit.QWebView(dia)
      webview.load(QtCore.QUrl.fromLocalFile(paths.DOC_INDEX))
    else:
      webview=QtWidgets.QTextBrowser(dia)
      try:
        with open(paths.DOC_INDEX, 'r') as fh:
          webview.setHtml(fh.read())
      except Exception:
        webview.setPlainText('Documentation not available.')
    verticalLayout.addWidget(webview)
    # set width of the page to fit the document and height to the same as the main window
    dia.resize(700, self.height())
    pos=-700
    screens=QtWidgets.QApplication.screens()
    for screen in screens:
      pos+=screen.geometry().width()
      if pos>self.pos().x():
        break
    dia.move(pos, dia.pos().y())
    dia.show()

  def aboutDialog(self):
    import qtpy
    from numpy.version import version as npversion
    from matplotlib import __version__ as mplversion
    from h5py.version import version as h5pyversion
    from h5py.version import hdf5_version as hdf5version
    try:
      from qtpy.QtCore import PYQT_VERSION_STR
      pyqtversion=PYQT_VERSION_STR
    except ImportError:
      pyqtversion='Unknown'

    QtWidgets.QMessageBox.about(self, 'About QuickNXS',
'''
QuickNXS - SNS Magnetism Reflectometer data reduction program
  Version %s on Python %s

Library Versions:
  Numpy %s
  Matplotlib %s
  Qt %s
  PyQt5 %s
  H5py %s
  HDF5 %s

Copyright 2012-2015 Artur Glavic. Modified in this fork since 2026-02-08 (see README.md).
This program comes with ABSOLUTELY NO WARRANTY.
This is free software: you may redistribute it and/or modify it under the terms of
the GNU General Public License, version 3. The license text is in the file LICENSE
that comes with this program, and at https://www.gnu.org/licenses/gpl-3.0.html
'''%(str_version, sys.version, npversion, mplversion,
     qtpy.QT_VERSION, pyqtversion, h5pyversion, hdf5version))
