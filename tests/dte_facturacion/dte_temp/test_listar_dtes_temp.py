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

"""Tests of the list of temporary DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_dtes_temporales


class TestListarDtesTemp(AbstractDteFacturacion):

    """Test class to list temporary DTE."""

    def test_listar_dtes_temp(self) -> None:
        """The list includes the newly issued temporary DTE."""
        dte_temporal = self._emitir_dte_temporal(self.datos)
        documentos = leer_dtes_temporales(
            self._listar_dtes_temp(self.contribuyente_rut),
        )
        self.assertIn(
            dte_temporal['codigo'],
            [documento['codigo'] for documento in documentos],
        )
        self._mostrar('dtes_temp', documentos)
