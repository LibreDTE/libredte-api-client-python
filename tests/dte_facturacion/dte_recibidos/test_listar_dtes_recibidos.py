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

"""Tests of the list of received DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_dtes_recibidos


class TestListarDtesRecibidos(AbstractDteFacturacion):

    """Test class to list received DTE."""

    def test_listar_dtes_recibidos(self) -> None:
        """The list only includes DTE of the searched date range."""
        documentos = leer_dtes_recibidos(
            self._listar_dtes_recibidos(self.contribuyente_rut),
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
        self._mostrar('dtes_recibidos', documentos)
