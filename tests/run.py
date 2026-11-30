#
# LibreDTE: Python API Client.
# Copyright (C) LibreDTE <https://www.libredte.cl>
#
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or (at your
# option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY
# or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Lesser General Public
# License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with this program. If not, see
# <https://www.gnu.org/licenses/lgpl.html>.
#

"""
Run the test cases of the library.

Usage: ``python tests/run.py [case]``, for example
``python tests/run.py dte_facturacion.dte_temp``. Without a case, it runs
all the tests of the ``tests`` folder.
"""

import argparse
import os
import sys
import unittest
from types import TracebackType
from typing import TYPE_CHECKING, Protocol, override

from dotenv import load_dotenv

app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, app_dir)


class _Flujo(Protocol):

    """Output stream that ``TextTestRunner`` gives to the result."""

    def write(self, s: str, /) -> object:
        """Write the text to the stream."""
        ...

    def flush(self) -> object:
        """Flush the stream."""
        ...

    def writeln(self, arg: str | None = None, /) -> None:
        """Write the text to the stream, followed by a line break."""
        ...


# For the type checkers, TextTestResult is generic in the type of the
# stream it receives; at runtime it is not and cannot be parameterized.
if TYPE_CHECKING:
    _ResultadoBase = unittest.TextTestResult[_Flujo]
else:
    _ResultadoBase = unittest.TextTestResult


class CustomTestResult(_ResultadoBase):

    """Test result that shows the details of the assertions."""

    @override
    def addFailure(
        self,
        test: unittest.TestCase,
        err: (
            tuple[type[BaseException], BaseException, TracebackType]
            | tuple[None, None, None]
        ),
    ) -> None:
        """Show the details of a failed assertion and record the failure."""
        exception_type, value, _ = err
        if exception_type is AssertionError:
            self.stream.writeln(f'\nFAIL: {test.id()}')
            self.stream.writeln(f'Assertion Error: {value}')
        # Standard handling for other errors
        super().addFailure(test, err)


tests_dir = os.path.dirname(os.path.abspath(__file__))

if os.path.exists(os.path.join(tests_dir, 'test.env')):
    load_dotenv(os.path.join(tests_dir, 'test.env'), override=True)

parser = argparse.ArgumentParser(
    description='Ejecución de los casos de prueba',
)
parser.add_argument(
    'test_case',
    nargs='?',
    default=None,
    help=(
        'Permite especificar un test a ejecutar '
        '(ej: "sii.test_contribuyentes")'
    ),
)
args = parser.parse_args()

loader = unittest.TestLoader()
suite = (
    loader.loadTestsFromName(args.test_case)
    if args.test_case
    else loader.discover(tests_dir)
)

runner = unittest.TextTestRunner(
    failfast=True,
    resultclass=CustomTestResult,
)
# The exit code tells the result (0: all pass, 1: some fail), so that make
# and the CI fail when a test fails.
try:
    result = runner.run(suite)
except KeyboardInterrupt:
    # Interrupted with Ctrl+C: standard SIGINT code (128 + 2).
    sys.exit(130)
sys.exit(0 if result.wasSuccessful() else 1)
