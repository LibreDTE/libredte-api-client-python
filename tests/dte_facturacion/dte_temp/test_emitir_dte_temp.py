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

"""Tests of the issuing of a temporary DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)


class TestEmitirDteTemp(AbstractDteFacturacion):

    """Test class to issue a temporary DTE."""

    def test_emitir_dte_temp(self) -> None:
        """On issue, the API returns the type and code of the temporary DTE."""
        dte_temporal = self._emitir_dte_temporal(self.datos)
        self.assertEqual(int(dte_temporal['dte']), 33)
        self.assertTrue(dte_temporal['codigo'])
        self._mostrar('dte_temporal', dte_temporal)
