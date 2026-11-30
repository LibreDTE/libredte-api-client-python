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

"""Tests of the list of real DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_dtes_emitidos


class TestListarDtesReales(AbstractDteFacturacion):

    """Test class to list real DTE."""

    def test_listar_dtes_reales(self) -> None:
        """
        The list only includes DTE of the searched date range.

        IMPORTANT: Issued DTE of the last 30 days are needed.
        """
        self._primer_dte_emitido()
        documentos = leer_dtes_emitidos(
            self._listar_dtes_reales(self.contribuyente_rut),
        )
        for documento in documentos:
            self.assertGreaterEqual(
                documento['fecha'],
                self.filtros['fecha_desde'],
            )
            self.assertLessEqual(
                documento['fecha'],
                self.filtros['fecha_hasta'],
            )
        self._mostrar('dtes_reales', documentos)
