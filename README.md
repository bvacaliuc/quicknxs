[![CI](https://github.com/bvacaliuc/quicknxs/actions/workflows/ci.yml/badge.svg?branch=next)](https://github.com/bvacaliuc/quicknxs/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/bvacaliuc/quicknxs/branch/next/graph/badge.svg)](https://codecov.io/gh/bvacaliuc/quicknxs)

# QuickNXS v1

Magnetism Reflectometer data reduction software (QuickNXS v1 fork).

## Usage

To run the gui, do the following:

```bash
make gui                    # runs the gui for Magnetism Reflectometer
make INSTRUMENT=ref_l gui   # runs the gui for Liquids Reflectometer
```

## Development

Install dependencies and run the test suite:

```bash
make install   # installs the pixi environment
make test      # runs the full pytest suite
make lint      # runs ruff static analysis
```

## License

QuickNXS v1 is free software: you can redistribute it and/or modify it under the terms of the
GNU General Public License as published by the Free Software Foundation, version 3 of the License
(SPDX: `GPL-3.0-only`). The full text is in the file [LICENSE](LICENSE).

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even
the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public
License for more details.

### Origin and changes

This repository is a modified version of QuickNXS by Artur Glavic
(<https://github.com/aglavic/quicknxs>). The original declared, in its `setup.py`:

    __author__="Artur Glavic"
    __copyright__="Copyright 2012-2015"
    __license__="GPL v3"

This fork starts from the original's branches `master` (commit `742c8e5`, 2018-08-13) and `py3_qt5`
(commit `8604e7b`, 2017-07-28). It has been modified since 2026-02-08: the port to Python 3 and Qt 5,
which the original began on its branch `py3_qt5`, was carried through; the environment and the build are
managed with pixi; and the program is developed further. The history of this repository records every
change with its author and its date.

Parts that come from other projects keep their own notices in their files or directories:
`quicknxs/mpfit.py`, `quicknxs/buzhug/`, and any directory that carries its own `LICENSE` file.
