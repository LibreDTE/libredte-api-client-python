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

"""Tests of the issuing of a real DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_dte_emitido, leer_objeto


class TestEmitirDteReal(AbstractDteFacturacion):

    """Test class to issue a real DTE."""

    def test_emitir_dte_real(self) -> None:
        """
        A real DTE (with folio) is generated from a temporary DTE.

        IMPORTANT: To issue a real DTE, the taxpayer must be enabled to do
        it, with an electronic signature.
        """
        dte_temporal = self._emitir_dte_temporal(self.datos)
        detalle = leer_objeto(
            self.dte.get_dte_temporal(
                dte_temporal['receptor'],
                dte_temporal['dte'],
                dte_temporal['codigo'],
                dte_temporal['emisor'],
            ),
        )
        dte_real = leer_dte_emitido(self.dte.emitir_dte_real(detalle))
        self.assertEqual(int(dte_real['dte']), 33)
        self.assertTrue(dte_real['folio'])
        self._mostrar('dte_real', dte_real)
