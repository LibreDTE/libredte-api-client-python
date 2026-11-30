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

"""Tests of the search of a specific received DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_dte_recibido


class TestBuscarDteRecibido(AbstractDteFacturacion):

    """Test class to search a specific received DTE."""

    def test_buscar_dte_recibido(self) -> None:
        """The search returns the requested received DTE."""
        documento = self._primer_dte_recibido()
        encontrado = leer_dte_recibido(
            self.dte.get_dte_recibido(
                documento['emisor'],
                documento['dte'],
                documento['folio'],
                self.contribuyente_rut,
            ),
        )
        self.assertEqual(str(encontrado['folio']), str(documento['folio']))
        self.assertEqual(str(encontrado['emisor']), str(documento['emisor']))
        self._mostrar('dte', encontrado)
