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

"""Tests of the query of the status of a real DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_dte_emitido


class TestConsultarEstadoDteReal(AbstractDteFacturacion):

    """Test class to query the status of a real DTE."""

    def test_consultar_estado_dte_real(self) -> None:
        """The query returns the real DTE with the given data."""
        documento = self._primer_dte_emitido()
        filtros = {
            'emisor': self.contribuyente_rut,
            'dte': documento['dte'],
            'folio': documento['folio'],
            'fecha': documento['fecha'],
            'total': documento['total'],
        }
        consultado = leer_dte_emitido(
            self.dte.dte_emitidos_consultar(filtros=filtros),
        )
        self.assertEqual(str(consultado['folio']), str(documento['folio']))
        self._mostrar('estado', consultado)
