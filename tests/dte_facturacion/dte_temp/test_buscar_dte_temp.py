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

"""Tests of the search of a specific temporary DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_dte_temporal


class TestBuscarDteTemp(AbstractDteFacturacion):

    """Test class to search a specific temporary DTE."""

    def test_buscar_dte_temp(self) -> None:
        """The search returns the newly issued temporary DTE."""
        dte_temporal = self._emitir_dte_temporal(self.datos)
        encontrado = leer_dte_temporal(
            self.dte.get_dte_temporal(
                dte_temporal['receptor'],
                dte_temporal['dte'],
                dte_temporal['codigo'],
                self.contribuyente_rut,
            ),
        )
        self.assertEqual(encontrado['codigo'], dte_temporal['codigo'])
        self.assertEqual(str(encontrado['dte']), str(dte_temporal['dte']))
        self._mostrar('dte', encontrado)
