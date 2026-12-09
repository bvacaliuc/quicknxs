#-*- coding: utf-8 -*-
"""Tests for the immediate-status / busy-scope responsiveness mechanism.

Covers the depth-counted busy scope on MainGUI, cursor balancing, exception
safety, and that the heavy handlers the user named (file open, OffSpec Preview
tab, Load Extraction) surface a message immediately and a uniform "Complete"
when they finish.
"""

import os
import unittest
from unittest.mock import patch

from qtpy.QtWidgets import QApplication, QMessageBox

from quicknxs.main_gui import MainGUI

_app = QApplication.instance() or QApplication([])

_test_dir = os.path.dirname(os.path.abspath(__file__))
TEST_DATASET = os.path.join(_test_dir, u'test1_histo.nxs')
statepath = os.path.join(os.path.expanduser('~/.quicknxs'), 'run_state.dat')


class BusyScopeTest(unittest.TestCase):
  def setUp(self):
    self.app = _app
    # Make sure no override cursor leaks in from a previous test.
    while QApplication.overrideCursor() is not None:
      QApplication.restoreOverrideCursor()
    if os.path.exists(statepath):
      os.remove(statepath)
    with patch.object(QMessageBox, 'warning', return_value=QMessageBox.No):
      self.gui = MainGUI([])
    # Run delayed triggers synchronously (no background thread).
    self.gui.trigger.stay_alive = False
    self.gui.trigger.wait()
    self.gui.trigger = lambda action, *args: self.gui.processDelayedTrigger(action, args)

  def tearDown(self):
    while QApplication.overrideCursor() is not None:
      QApplication.restoreOverrideCursor()
    self.gui.close()
    if os.path.exists(statepath):
      os.remove(statepath)

  # -- core mechanism --------------------------------------------------------
  def test_busy_shows_message_immediately_then_complete(self):
    self.assertEqual(self.gui._busy_depth, 0)
    with self.gui.busy(u'Doing X...'):
      self.assertEqual(self.gui._busy_depth, 1)
      self.assertEqual(self.gui.activity_indicator.text(), u'Doing X...')
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertEqual(self.gui.activity_indicator.text(), u'Complete')

  def test_nested_scopes_signal_complete_once_at_outermost(self):
    with self.gui.busy(u'Outer...'):
      with self.gui.busy(u'Inner...'):
        self.assertEqual(self.gui._busy_depth, 2)
        self.assertEqual(self.gui.activity_indicator.text(), u'Inner...')
      # inner left -> depth back to 1, NOT complete yet
      self.assertEqual(self.gui._busy_depth, 1)
      self.assertNotEqual(self.gui.activity_indicator.text(), u'Complete')
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertEqual(self.gui.activity_indicator.text(), u'Complete')

  def test_busy_releases_scope_and_cursor_on_exception(self):
    with self.assertRaises(ValueError):
      with self.gui.busy(u'Boom...'):
        raise ValueError('boom')
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertIsNone(QApplication.overrideCursor())

  def test_wait_cursor_pushed_once_and_restored(self):
    self.assertIsNone(QApplication.overrideCursor())
    with self.gui.busy(u'x'):
      self.assertIsNotNone(QApplication.overrideCursor())
      with self.gui.busy(u'y'):
        self.assertIsNotNone(QApplication.overrideCursor())
      # still busy at depth 1 -> cursor remains
      self.assertIsNotNone(QApplication.overrideCursor())
    self.assertIsNone(QApplication.overrideCursor())

  def test_custom_done_message(self):
    with self.gui.busy(u'Working...', done=u'Saved'):
      pass
    self.assertEqual(self.gui.activity_indicator.text(), u'Saved')

  # -- handlers the user named ----------------------------------------------
  def test_fileopen_surfaces_complete_when_idle(self):
    self.gui.fileOpen(TEST_DATASET, do_plot=True)
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertEqual(self.gui.activity_indicator.text(), u'Complete')
    self.assertIsNone(QApplication.overrideCursor())

  def test_offspec_tab_announces_before_rendering(self):
    self.gui.fileOpen(TEST_DATASET, do_plot=True)
    # Spy on plot_offspec to capture the status text *while* it runs.
    seen = {}

    def spy():
      seen['msg'] = self.gui.activity_indicator.text()
      seen['depth'] = self.gui._busy_depth

    self.gui.ui.plotTab.setCurrentIndex(3)
    with patch.object(self.gui, 'plot_offspec', side_effect=spy):
      self.gui.plotActiveTab()
    self.assertEqual(seen.get('msg'), u'Rendering off-specular preview...')
    self.assertGreaterEqual(seen.get('depth', 0), 1)
    # back to idle afterwards
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertEqual(self.gui.activity_indicator.text(), u'Complete')

  # -- phase 2a: cursor classification + coalesced continuous status --------
  def test_busy_show_cursor_false_sets_no_cursor(self):
    with self.gui.busy(u'Opening dialog...', show_cursor=False):
      self.assertIsNone(QApplication.overrideCursor())
      self.assertEqual(self.gui._busy_depth, 1)
    self.assertIsNone(QApplication.overrideCursor())
    self.assertEqual(self.gui.activity_indicator.text(), u'Complete')

  def test_busy_show_cursor_true_sets_cursor(self):
    with self.gui.busy(u'Heavy work...', show_cursor=True):
      self.assertIsNotNone(QApplication.overrideCursor())
    self.assertIsNone(QApplication.overrideCursor())

  def test_activity_transient_is_coalesced_no_cursor_no_scope(self):
    self.gui._activity_transient(u'Adjusting region...')
    self.assertEqual(self.gui._busy_depth, 0)            # not a busy scope
    self.assertIsNone(QApplication.overrideCursor())     # no wait cursor
    self.assertTrue(self.gui.activity_indicator.is_settling())
    self.assertEqual(self.gui.activity_indicator.text(), u'Adjusting region...')
    self.assertNotEqual(self.gui.activity_indicator.text(), u'Complete')

  def test_changeRegionValues_uses_coalesced_status(self):
    self.gui.fileOpen(TEST_DATASET, do_plot=True)
    # plot_projections (during do_plot) set proj_lines, so the guard passes.
    self.gui.changeRegionValues()
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertIsNone(QApplication.overrideCursor())
    self.assertTrue(self.gui.activity_indicator.is_settling())
    self.assertNotEqual(self.gui.activity_indicator.text(), u'Complete')

  def test_changeActiveChannel_surfaces_complete(self):
    self.gui.fileOpen(TEST_DATASET, do_plot=True)
    self.gui.changeActiveChannel()
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertEqual(self.gui.activity_indicator.text(), u'Complete')
    self.assertIsNone(QApplication.overrideCursor())

  def test_reduceDatasets_opens_without_residual_cursor(self):
    self.gui.reduction_list = [object()]
    self.gui.ref_list_channels = ['x']
    with patch('quicknxs.main_gui.ReduceDialog') as MockDlg:
      MockDlg.return_value.exec_.return_value = 0
      self.gui.reduceDatasets()
    self.assertEqual(self.gui._busy_depth, 0)
    # dialog is interactive -> no wait cursor was pushed
    self.assertIsNone(QApplication.overrideCursor())
    self.assertEqual(self.gui.activity_indicator.text(), u'Complete')

  def test_loadextraction_announces_immediately(self):
    # Patch the file dialog to return our test .dat path is overkill; instead
    # verify the busy scope is entered before the (mocked) heavy work runs.
    seen = {}

    def fake_clear(*a, **k):
      seen['msg'] = self.gui.activity_indicator.text()
      seen['depth'] = self.gui._busy_depth
      # raise to abort the rest of loadExtraction cleanly
      raise RuntimeError('stop here')

    with patch.object(self.gui, 'clearRefList', side_effect=fake_clear):
      try:
        self.gui.loadExtraction(filename=u'/nonexistent/extraction.dat')
      except RuntimeError:
        pass
    self.assertEqual(seen.get('msg'), u'Loading extraction...')
    self.assertEqual(seen.get('depth'), 1)
    # scope released despite the exception
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertIsNone(QApplication.overrideCursor())

  def test_liqref_reduction_announces_before_reducing(self):
    """K10, B2 (T2): where the window's LIQREF model is pending, calc_refl reduces inside the program's busy scope:
    inside the stood-in reduction the indicator shows the message and a scope is open; afterwards "Complete", no
    scope, no cursor. A second calc_refl reduces nothing and opens no scope. A reduction that raises K2's error
    leaves no scope and no cursor. Every number and name here is made up."""
    from quicknxs.liqref import adapter

    seen, calls = [], []

    def reduce_recipe(recipe):
      calls.append(1)
      seen.append((self.gui.activity_indicator.text(), self.gui._busy_depth))
      return _liqref_result(list(recipe.runs))

    self.gui.liqref.set_recipe(_liqref_recipe())
    _liqref_active(self.gui, _LIQREF_RUNS[1])
    self.assertTrue(self.gui.liqref.pending)
    with patch.object(adapter, 'reduce_recipe', reduce_recipe):
      self.gui.calc_refl()
      self.assertEqual(seen, [(u'Reducing LIQREF sequence...', 1)])
      self.assertEqual(self.gui._busy_depth, 0)
      self.assertEqual(self.gui.activity_indicator.text(), u'Complete')
      self.assertIsNone(QApplication.overrideCursor())
      with patch.object(self.gui, '_activity_begin', wraps=self.gui._activity_begin) as begun:
        self.gui.calc_refl()
      self.assertEqual(len(calls), 1)
      self.assertEqual(begun.call_count, 0)

    def refusing(recipe):
      raise adapter.LiqrefError('made up: the library refused')

    self.gui.liqref.set_recipe(_liqref_recipe(runs=_LIQREF_RUNS[:2]))
    self.assertTrue(self.gui.liqref.pending)
    with patch.object(adapter, 'reduce_recipe', refusing):
      self.gui.calc_refl()
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertIsNone(QApplication.overrideCursor())
    self.assertTrue(self.gui.refl.said)

    # the model keeps K2's error and any other Exception; only an interrupt leaves the reduction, and the scope is
    # left for it too
    def interrupted(recipe):
      raise KeyboardInterrupt()

    self.gui.liqref.set_recipe(_liqref_recipe(runs=_LIQREF_RUNS[1:]))
    self.assertTrue(self.gui.liqref.pending)
    with patch.object(adapter, 'reduce_recipe', interrupted):
      with self.assertRaises(KeyboardInterrupt):
        self.gui.calc_refl()
    self.assertEqual(self.gui._busy_depth, 0)
    self.assertIsNone(QApplication.overrideCursor())

    # (v2) a run the pending sequence does not hold: no scope over three calc_refl, nothing reduced
    model = self.gui.liqref
    model.set_recipe(_liqref_recipe())
    _liqref_active(self.gui, 86519)
    self.assertTrue(model.pending)
    del calls[:], seen[:]
    before = model.reductions  # the window's model counts over the whole test: what these calls add is asked
    with patch.object(adapter, 'reduce_recipe', reduce_recipe), \
        patch.object(self.gui, '_activity_begin', wraps=self.gui._activity_begin) as begun:
      for _tick in range(3):
        self.gui.calc_refl()
    self.assertEqual((begun.call_count, model.reductions - before, len(self.gui.refl.Q)), (0, 0, 0))
    # (v2) a setting changed after a reduction: the next calc_refl for a run of the sequence reduces in the scope
    _liqref_active(self.gui, _LIQREF_RUNS[1])
    before = model.reductions
    with patch.object(adapter, 'reduce_recipe', reduce_recipe):
      self.gui.calc_refl()
      recipe = model.recipe
      recipe.settings['DBname'] = list(recipe.settings['DBname'][::-1])
      model.set_recipe(recipe)
      self.gui.calc_refl()
    self.assertEqual(seen, [(u'Reducing LIQREF sequence...', 1)] * 2)
    self.assertEqual(model.reductions - before, 2)
    # (v2) after a reduction that failed: no scope, nothing reduced again
    model.set_recipe(_liqref_recipe(runs=_LIQREF_RUNS[1:]))
    with patch.object(adapter, 'reduce_recipe', refusing):
      self.gui.calc_refl()
      count = model.reductions
      with patch.object(self.gui, '_activity_begin', wraps=self.gui._activity_begin) as begun:
        self.gui.calc_refl()
    self.assertEqual((begun.call_count, model.reductions), (0, count))

  def test_liqref_open_is_acknowledged_at_once(self):
    """K11, B9 (T8): "Load Extraction" of a file of the new workflow: inside a stand-in for the model's open_file the
    indicator shows "Loading extraction..." and one scope is open; when it has returned for a sequence that opens
    and reduces, no scope, no cursor, "Complete", and the outermost scope was entered once. Every number and name
    here is made up, but the run of the repository's own LIQREF file."""
    import pathlib
    import tempfile

    from quicknxs.liqref import adapter
    from tests.liqref_open_reduced_file_test import _give_model, _sequence_for_the_window

    with tempfile.TemporaryDirectory(prefix='quicknxs-k11-t8-') as folder:
      path, raw, beams, _first = _sequence_for_the_window(pathlib.Path(folder))
      model = _give_model(self.gui, raw, beams)
      inside, depths = [], []
      real_open, real_begin = model.open_file, self.gui._activity_begin

      def open_file(filename):
        inside.append((self.gui.activity_indicator.text(), self.gui._busy_depth))
        return real_open(filename)

      def begin(*args, **named):
        depths.append(self.gui._busy_depth)
        return real_begin(*args, **named)

      with patch.object(model, 'open_file', open_file), patch.object(self.gui, '_activity_begin', begin), \
          patch.object(adapter, 'reduce_recipe', lambda recipe: _liqref_result(list(recipe.runs))):
        self.gui.loadExtraction(path)
      self.assertEqual(inside, [(u'Loading extraction...', 1)])
      self.assertGreater(len(self.gui.refl.Q), 0)  # it opened and reduced
      self.assertEqual(self.gui._busy_depth, 0)
      self.assertIsNone(QApplication.overrideCursor())
      self.assertEqual(self.gui.activity_indicator.text(), u'Complete')
      self.assertEqual(depths.count(0), 1)


# K10's made-up LIQREF sequence for the test above (no file: a made-up LRDataset in a made-up container)
_LIQREF_RUNS = [86511, 86512, 86513]


def _liqref_result(runs):
  import numpy as np
  from quicknxs.liqref.adapter import Angle, Curve, Result

  angles = tuple(Angle(position, run, np.array([0.01, 0.02]) * position, np.array([1.0, 0.5]),
                       np.array([0.1, 0.05]), np.array([0.001, 0.002])) for position, run in enumerate(runs, 1))
  return Result(angles, Curve(np.array([0.01]), np.array([1.0]), np.array([0.1]), np.array([0.001])), {}, 'made-up',
                '1' * 40, '')


def _liqref_recipe(runs=_LIQREF_RUNS):
  from quicknxs.liqref.adapter import Recipe

  return Recipe(runs=list(runs), settings={'DBname': ['DB_made_up_%d.txt' % (i + 1) for i in range(len(runs))]},
                experiment='IPTS-97591', raw_directory='/made/up/raw', direct_beam_directory='/made/up/beams')


class _LiqrefContainer(object):
  def __init__(self, dataset):
    self.dataset, self.number, self.lambda_center = dataset, dataset.number, dataset.lambda_center

  def __getitem__(self, key):
    return [self.dataset][key] if isinstance(key, (int, slice)) else self.dataset

  def __len__(self):
    return 1


def _liqref_active(gui, run):
  from quicknxs.qreduce import LRDataset

  dataset = LRDataset()
  dataset.number, dataset.origin, dataset.read_options = run, ('/made/up/REF_L_%d.nxs.h5' % run, 'x'), {}
  gui.channels, gui.active_channel, gui.active_data = ['x'], 'x', _LiqrefContainer(dataset)


if __name__ == '__main__':
  unittest.main()
