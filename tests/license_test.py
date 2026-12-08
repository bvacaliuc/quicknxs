"""The program's licence, in each place it is stated (gpl-v3-declared, K23, B6): the root's LICENSE, the installed
package's metadata, the About dialog and the README. Each test fails when its place is taken away."""
import glob
import hashlib
import os
import sysconfig

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The Free Software Foundation's text of the GNU GPL, version 3, as GNU packages ship it in their COPYING.
GPL3_SHA256 = "8ceb4b9ee5adedde47b31e975c1d90c73ad27b6b165a1dcd80c7c545eb65b903"
ABOUT = ("Copyright 2012-2015 Artur Glavic", "2026-02-08", "ABSOLUTELY NO WARRANTY",
         "GNU General Public License, version 3", "LICENSE", "https://www.gnu.org/licenses/")
README = ("## License", "GNU General Public License", "version 3 of the License", "GPL-3.0-only", "(LICENSE)",
          "WITHOUT ANY WARRANTY", "https://github.com/aglavic/quicknxs", '__author__="Artur Glavic"',
          '__copyright__="Copyright 2012-2015"', '__license__="GPL v3"', "742c8e5", "2018-08-13", "8604e7b",
          "2017-07-28", "2026-02-08")


def _sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def test_license_file_is_the_gpl3_text():
    """T1 (B1): LICENSE at the root is the GPL v3 text, byte for byte."""
    path = os.path.join(REPO, "LICENSE")
    assert os.path.isfile(path), "no LICENSE at the root"
    assert _sha256(path) == GPL3_SHA256


def test_installed_metadata_names_the_license():
    """T2 (B2): the installed package's metadata -- the one quicknxs_v1-*.dist-info in the environment's site-packages,
    not the tracked egg-info at the root that the test path puts first -- holds License-Expression GPL-3.0-only and
    License-File LICENSE, and carries the file, equal to the root's."""
    found = glob.glob(os.path.join(sysconfig.get_paths()["purelib"], "quicknxs_v1-*.dist-info"))
    assert len(found) == 1, found
    with open(os.path.join(found[0], "METADATA"), encoding="utf-8") as handle:
        fields = handle.read().split("\n\n", 1)[0].splitlines()
    assert "License-Expression: GPL-3.0-only" in fields, fields
    assert "License-File: LICENSE" in fields, fields
    carried = os.path.join(found[0], "licenses", "LICENSE")
    assert os.path.isfile(carried) and _sha256(carried) == GPL3_SHA256, carried


def test_about_dialog_states_the_license(monkeypatch):
    """T3 (B5): the text the About dialog shows holds the notices; the message box's `about` is replaced and
    `aboutDialog` called with a stand-in for the window (no main window is built)."""
    from qtpy import QtWidgets

    from quicknxs.main_gui import MainGUI

    shown = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "about", lambda parent, title, text: shown.append(text))
    MainGUI.aboutDialog(object())
    assert len(shown) == 1, shown
    for needed in ABOUT:
        assert needed in shown[0], (needed, shown[0])


def test_readme_states_the_license():
    """T4 (B4): README.md ends with the section "License" and holds each of its notices."""
    with open(os.path.join(REPO, "README.md"), encoding="utf-8") as handle:
        text = handle.read()
    assert "## License" in text
    section = text[text.index("## License"):]
    for needed in README:
        assert needed in section, needed
