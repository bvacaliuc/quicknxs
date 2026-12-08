__all__=['test_suites']

import os
from glob import glob

# Choose Qt's offscreen platform before any test module is imported below: three of them make a QApplication
# when imported, which is before tests/conftest.py runs. Without this the listing dies where there is no display
# and draws on the display where there is one. A platform that is already set is respected.
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

test_modules=list(map(os.path.basename, glob(os.path.join(os.path.dirname(__file__), '*.py'))))
test_modules.remove('__init__.py')
test_modules=[test[:-3] for test in test_modules]

test_suites={}

# read all test modules and collect their test suites
for module_name in test_modules:
  test_module=__import__('tests.'+module_name, fromlist=[module_name])
  if 'suite' in test_module.__dict__:
    test_suites[module_name]=test_module.suite
